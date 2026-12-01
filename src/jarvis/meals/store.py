# src/jarvis/meals/store.py
"""R9 I0 seam S5 (docs/plans/r9-kitchen.md v9.0.1 sections 4.4, 4.5, 6; ADR-67; frozen: a change
needs a contract line in docs/plans/r9-integration/I0-SEAMS.md): the kitchen's sealed stores.

    {prefix}kitchen_meals/{uid}_{yyyymmdd}  uid, day, v, kid, n, updated_at, blob = AES-GCM(JSON
                                            {day, meals}) under the keyring's `coach` purpose
                                            (health data, ADR-51, ADR-67), AAD
                                            "kitchen_meals/{uid}/v1"
    {prefix}kitchen_dishes/{uid}_{page}     uid, page, v, kid, n, updated_at, blob = AES-GCM(JSON
                                            DishPage) under `kitchen`, AAD
                                            "kitchen_dishes/{uid}/{page}/v1"; pages 0..5
    {prefix}kitchen_products/{uid}          uid, v, kid, n, updated_at, blob = AES-GCM(JSON
                                            {products, containers}) under `kitchen`, AAD
                                            "kitchen_products/{uid}/v1"

No keyring: `MealsOff`, and nothing is written (never in clear). A document that won't open or
is not its shape is `MealsUnavailable` and is never overwritten; one day or page that won't open
never hides, blocks or deletes the others. Meals: at most `MEALS_PER_DAY` a day, swept after
`keep_days` (the setting `coach_keep_days`, 90). The dish library: at most `DISHES_MAX` dishes in
pages of `PAGE_SIZE` (Firestore's 1 MiB a document), each keeping its newest `PRINTS_MAX`
fingerprints. Products: at most `PRODUCTS_MAX`, one per barcode. Logs carry class names and
counts only: never a dish's name, a value, a fingerprint or a product.
"""

from __future__ import annotations

import json
import secrets
from collections.abc import Callable
from datetime import date, datetime, timedelta
from typing import Any, TypeVar

from pydantic import BaseModel, ValidationError

from jarvis.integrations.vault import VaultError
from jarvis.keyring import KEY_ID, Keyring
from jarvis.logging import get_logger
from jarvis.meals.models import (
    CONTAINERS_MAX,
    DISHES_MAX,
    MEAL_ID,
    MEALS_PER_DAY,
    PAGE_SIZE,
    PAGES,
    PRINTS_MAX,
    PRODUCT_ID,
    PRODUCTS_MAX,
    Container,
    Dish,
    DishPage,
    Fingerprint,
    Meal,
    MealIn,
    Product,
)
from jarvis.notify.quiet import local
from jarvis.storage.docs import Delete, Doc, Docs, DocTx, Query
from jarvis.storage.sessions import safe_id

log = get_logger(__name__)

T = TypeVar("T")
MEALS, DISHES, PRODUCTS = "kitchen_meals", "kitchen_dishes", "kitchen_products"
MEALS_PURPOSE, KITCHEN_PURPOSE = "coach", "kitchen"
VERSION = 1
KEEP_DAYS, KEEP_DAYS_RANGE = 90, (7, 365)
BLOB_MAX = 900_000  # under Firestore's 1 MiB a document
FUTURE_S = 300  # a meal's time may run five minutes ahead of the server's clock, no more


class MealsOff(RuntimeError):
    def __init__(self) -> None:
        super().__init__("Meals aren't kept, Sir: JARVIS has no token key to seal them.")


class MealsUnavailable(RuntimeError):
    def __init__(self) -> None:
        super().__init__("Your kitchen records couldn't be read just now, Sir.")


class MealDayFull(ValueError):
    def __init__(self) -> None:
        super().__init__("That day already holds 30 meals, Sir. Delete one first.")


class TooLarge(ValueError):
    def __init__(self) -> None:
        super().__init__("That is too large to keep, Sir.")


class LibraryFull(ValueError):
    def __init__(self, what: str = "dishes", most: int = DISHES_MAX) -> None:
        super().__init__(f"JARVIS keeps at most {most} {what}, Sir. Delete one first.")


def _uid(uid: str) -> str:
    if not isinstance(uid, str) or not safe_id(uid):
        raise ValueError("invalid user id")
    return uid


def _key(name: str) -> str:
    return " ".join(name.split()).casefold()


class _Sealed:
    """JSON in, AES-GCM out, under one keyring purpose; no keyring: `MealsOff`."""

    def __init__(self, keyring: Keyring | None, purpose: str) -> None:
        self._ring, self.purpose = keyring, purpose

    @property
    def on(self) -> bool:
        return self._ring is not None

    def ring(self) -> Keyring:
        if self._ring is None:
            raise MealsOff()
        return self._ring

    def seal(self, aad: str, data: dict[str, Any]) -> str:
        plain = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()
        blob = self.ring().cipher(self.purpose).encrypt(plain, aad=aad)
        if len(blob) > BLOB_MAX:
            raise TooLarge()
        return blob

    def open(self, aad: str, doc: Doc) -> dict[str, Any]:
        try:
            data = json.loads(self.ring().cipher(self.purpose).decrypt(str(doc["blob"]), aad=aad))
            if not isinstance(data, dict):
                raise ValueError("not an object")
            return data
        except (KeyError, TypeError, ValueError, VaultError) as exc:
            log.error("a sealed kitchen record did not open", extra={"error": type(exc).__name__})
            raise MealsUnavailable() from None


async def _query(docs: Docs, collection: str, uid: str) -> list[tuple[str, Doc]]:
    try:
        return await docs.query(Query(collection, where=("uid", _uid(uid))))
    except ValueError:
        raise
    except Exception as exc:  # noqa: BLE001 - the store: plain words, the class in the log
        log.warning("kitchen records unreadable", extra={"error": type(exc).__name__})
        raise MealsUnavailable() from None


def _model(model: type[BaseModel], raw: object) -> Any:
    try:
        return model.model_validate(raw)
    except ValidationError:
        log.error("a kitchen record is not its shape", extra={"model": model.__name__})
        raise MealsUnavailable() from None


# ---- meals (sealed `coach`) ---------------------------------------------------------------------
class MealStore:
    def __init__(
        self,
        docs: Docs,
        keyring: Keyring | None,
        *,
        prefix: str = "jarvis_",
        now: Callable[[], datetime],
        tz: str = "Asia/Kolkata",
        keep_days: int = KEEP_DAYS,
    ) -> None:
        self._docs, self._seal, self._prefix = docs, _Sealed(keyring, MEALS_PURPOSE), prefix
        self._now, self._tz = now, tz
        self.keep_days = min(KEEP_DAYS_RANGE[1], max(KEEP_DAYS_RANGE[0], int(keep_days)))

    @property
    def sealed(self) -> bool:
        return self._seal.on

    def _today(self) -> date:
        return local(self._now(), self._tz).date()

    def _path(self, uid: str, day: str) -> str:
        return f"{self._prefix}{MEALS}/{_uid(uid)}_{day.replace('-', '')}"

    def _open(self, uid: str, doc: Doc) -> list[Meal]:
        data = self._seal.open(f"{MEALS}/{uid}/v1", doc)
        if data.get("day") != doc.get("day") or not isinstance(data.get("meals"), list):
            log.error("a kept meal day moved or is not a list")
            raise MealsUnavailable()
        return [_model(Meal, m) for m in data["meals"]]

    def _doc(self, uid: str, day: str, meals: list[Meal]) -> Doc:
        data = {"day": day, "meals": [m.model_dump(mode="json") for m in meals]}
        return {
            "uid": uid,
            "day": day,
            "v": VERSION,
            "kid": KEY_ID,
            "n": len(meals),
            "blob": self._seal.seal(f"{MEALS}/{uid}/v1", data),
            "updated_at": self._now().isoformat(),
        }

    def day_of(self, meal: MealIn) -> str:
        """The meal's own day in his zone; never ahead of now, never before the kept days."""
        at = datetime.fromisoformat(meal.at.replace("Z", "+00:00"))
        if (at - self._now()).total_seconds() > FUTURE_S:
            raise ValueError("a meal is logged when it was eaten, not ahead")
        day = local(at, self._tz).date()
        if day < self._today() - timedelta(days=self.keep_days - 1):
            raise ValueError("that day is older than the meals JARVIS keeps")
        return day.isoformat()

    async def keep(self, uid: str, meal: MealIn) -> Meal:
        """Keep one confirmed meal (A's service builds `meal`); its id is given here."""
        _uid(uid)
        self._seal.ring()
        kept = Meal.model_validate({**meal.model_dump(), "id": "ml_" + secrets.token_hex(6)})
        day = self.day_of(meal)
        path = self._path(uid, day)

        async def work(tx: DocTx) -> Meal:
            old = await tx.get(path)
            meals = self._open(uid, old) if old else []
            if len(meals) >= MEALS_PER_DAY:
                raise MealDayFull()
            tx.set(path, self._doc(uid, day, [*meals, kept]))
            return kept

        return await self._docs.transaction(work)

    async def list(self, uid: str, *, days: int = 1) -> list[Meal]:
        """Newest first, over `days` days (today is 1); a day that won't open is left out."""
        self._seal.ring()
        first = self._today() - timedelta(days=max(1, min(int(days), self.keep_days)) - 1)
        found: list[Meal] = []
        bad = 0
        for _, doc in await _query(self._docs, f"{self._prefix}{MEALS}", uid):
            if str(doc.get("day", "")) < first.isoformat():
                continue
            try:
                found.extend(self._open(uid, doc))
            except MealsUnavailable:
                bad += 1
        if bad and not found:
            raise MealsUnavailable()
        return sorted(found, key=lambda m: m.at, reverse=True)

    async def count(self, uid: str) -> int:
        return len(await self.list(uid, days=self.keep_days)) if self.sealed else 0

    async def delete(self, uid: str, mid: str) -> bool:
        if not isinstance(mid, str) or not MEAL_ID.match(mid):
            return False
        for _, doc in await _query(self._docs, f"{self._prefix}{MEALS}", uid):
            day = str(doc.get("day", ""))
            try:
                if not any(m.id == mid for m in self._open(uid, doc)):
                    continue
            except MealsUnavailable:
                continue  # that day stays as it is
            path = self._path(uid, day)

            async def work(tx: DocTx, path: str = path, day: str = day) -> bool:
                old = await tx.get(path)
                meals = self._open(uid, old) if old else []
                left = [m for m in meals if m.id != mid]
                if left:
                    tx.set(path, self._doc(uid, day, left))
                else:
                    tx.delete(path)
                return len(left) < len(meals)

            return await self._docs.transaction(work)
        return False

    async def delete_all(self, uid: str) -> int:
        rows = await _query(self._docs, f"{self._prefix}{MEALS}", uid)
        if rows:
            await self._docs.write([Delete(f"{self._prefix}{MEALS}/{i}") for i, _ in rows])
        return sum(int(d.get("n", 0)) for _, d in rows)

    async def sweep(self, uid: str) -> int:
        first = (self._today() - timedelta(days=self.keep_days - 1)).isoformat()
        rows = await _query(self._docs, f"{self._prefix}{MEALS}", uid)
        old = [i for i, d in rows if str(d.get("day", "")) < first]
        if old:
            await self._docs.write([Delete(f"{self._prefix}{MEALS}/{i}") for i in old])
        return len(old)

    async def export(self, uid: str) -> dict[str, Any]:
        if not self.sealed:
            return {"meals": []}
        meals = await self.list(uid, days=self.keep_days)
        return {"meals": [m.model_dump(mode="json") for m in meals]}


# ---- the dish library (sealed `kitchen`, pages of 25) -------------------------------------------
class DishStore:
    def __init__(
        self,
        docs: Docs,
        keyring: Keyring | None,
        *,
        prefix: str = "jarvis_",
        now: Callable[[], datetime],
    ) -> None:
        self._docs, self._seal, self._prefix = docs, _Sealed(keyring, KITCHEN_PURPOSE), prefix
        self._now = now

    @property
    def sealed(self) -> bool:
        return self._seal.on

    def _path(self, uid: str, page: int) -> str:
        if not 0 <= page < PAGES:
            raise ValueError("not a page of the dish library")
        return f"{self._prefix}{DISHES}/{_uid(uid)}_{page}"

    def _open(self, uid: str, page: int, doc: Doc | None) -> DishPage:
        if not doc:
            return DishPage(page=page)
        got: DishPage = _model(DishPage, self._seal.open(f"{DISHES}/{uid}/{page}/v1", doc))
        if got.page != page:
            log.error("a dish page moved")
            raise MealsUnavailable()
        return got

    def _doc(self, uid: str, got: DishPage) -> Doc:
        return {
            "uid": uid,
            "page": got.page,
            "v": VERSION,
            "kid": KEY_ID,
            "n": len(got.dishes),
            "blob": self._seal.seal(f"{DISHES}/{uid}/{got.page}/v1", got.model_dump(mode="json")),
            "updated_at": self._now().isoformat(),
        }

    async def pages(self, uid: str) -> list[DishPage]:
        """Every page he has (the phone's suggestions read them once a session)."""
        self._seal.ring()
        rows = await _query(self._docs, f"{self._prefix}{DISHES}", uid)
        out: list[DishPage] = []
        for _, doc in sorted(rows, key=lambda r: int(r[1].get("page", 0))):
            try:
                out.append(self._open(uid, int(doc.get("page", -1)), doc))
            except (MealsUnavailable, ValueError):
                continue  # one page that won't open never hides the others
        return out

    async def dishes(self, uid: str) -> list[Dish]:
        return [d for p in await self.pages(uid) for d in p.dishes]

    async def learn(
        self, uid: str, name: str, print_: Fingerprint, link: str | None = None
    ) -> Dish:
        """A confirmed photo's fingerprint joins its dish (its newest `PRINTS_MAX` kept); a new name
        starts a dish on the first page with room. `LibraryFull` past `DISHES_MAX`."""
        self._seal.ring()
        named = Dish(name=name, link=link)  # validates his words and the link
        pages = {p.page: p for p in await self.pages(uid)}
        home = next(
            (p.page for p in pages.values() for d in p.dishes if _key(d.name) == _key(named.name)),
            None,
        )
        if home is None:
            if sum(len(p.dishes) for p in pages.values()) >= DISHES_MAX:
                raise LibraryFull()
            home = next(
                i for i in range(PAGES) if len(pages.get(i, DishPage(page=i)).dishes) < PAGE_SIZE
            )
        path = self._path(uid, home)
        at = self._now().isoformat()

        async def work(tx: DocTx) -> Dish:
            got = self._open(uid, home, await tx.get(path))
            old = next((d for d in got.dishes if _key(d.name) == _key(named.name)), None)
            if old is None and len(got.dishes) >= PAGE_SIZE:
                raise LibraryFull()
            prints = (*(old.prints if old else ()), print_)[-PRINTS_MAX:]
            dish = Dish(
                name=old.name if old else named.name,
                link=link or (old.link if old else None),
                prints=prints,
                updated_at=at,
            )
            rest = tuple(d for d in got.dishes if d is not old)
            tx.set(path, self._doc(uid, DishPage(page=home, dishes=(*rest, dish))))
            return dish

        return await self._docs.transaction(work)

    async def forget(self, uid: str, name: str) -> bool:
        """One dish and its fingerprints go (Privacy, or Correct in the pane)."""
        for page in await self.pages(uid):
            if not any(_key(d.name) == _key(name) for d in page.dishes):
                continue
            path, at = self._path(uid, page.page), page.page

            async def work(tx: DocTx, path: str = path, at: int = at) -> bool:
                got = self._open(uid, at, await tx.get(path))
                left = tuple(d for d in got.dishes if _key(d.name) != _key(name))
                if left:
                    tx.set(path, self._doc(uid, DishPage(page=at, dishes=left)))
                else:
                    tx.delete(path)
                return len(left) < len(got.dishes)

            return await self._docs.transaction(work)
        return False

    async def count(self, uid: str) -> tuple[int, int]:
        """(dishes, fingerprints): nothing opened needs to be shown to count them."""
        if not self.sealed:
            return (0, 0)
        found = await self.dishes(uid)
        return (len(found), sum(len(d.prints) for d in found))

    async def delete_all(self, uid: str) -> int:
        rows = await _query(self._docs, f"{self._prefix}{DISHES}", uid)
        if rows:
            await self._docs.write([Delete(f"{self._prefix}{DISHES}/{i}") for i, _ in rows])
        return sum(int(d.get("n", 0)) for _, d in rows)

    async def export(self, uid: str) -> dict[str, Any]:
        if not self.sealed:
            return {"dishes": []}
        return {"dishes": [d.model_dump(mode="json") for d in await self.dishes(uid)]}


# ---- products he scanned and containers he set up (sealed `kitchen`, one document) --------------
class ProductStore:
    def __init__(
        self,
        docs: Docs,
        keyring: Keyring | None,
        *,
        prefix: str = "jarvis_",
        now: Callable[[], datetime],
    ) -> None:
        self._docs, self._seal, self._prefix = docs, _Sealed(keyring, KITCHEN_PURPOSE), prefix
        self._now = now

    @property
    def sealed(self) -> bool:
        return self._seal.on

    def _path(self, uid: str) -> str:
        return f"{self._prefix}{PRODUCTS}/{_uid(uid)}"

    def _open(self, uid: str, doc: Doc | None) -> tuple[list[Product], list[Container]]:
        if not doc:
            return [], []
        data = self._seal.open(f"{PRODUCTS}/{uid}/v1", doc)
        raw_p, raw_c = data.get("products", []), data.get("containers", [])
        if not isinstance(raw_p, list) or not isinstance(raw_c, list):
            raise MealsUnavailable()
        return [_model(Product, p) for p in raw_p], [_model(Container, c) for c in raw_c]

    async def _read(self, uid: str) -> tuple[list[Product], list[Container]]:
        self._seal.ring()
        try:
            doc = await self._docs.get(self._path(uid))
        except ValueError:
            raise
        except Exception as exc:  # noqa: BLE001 - the store: plain words
            log.warning("kitchen products unreadable", extra={"error": type(exc).__name__})
            raise MealsUnavailable() from None
        return self._open(uid, doc)

    async def _change(
        self,
        uid: str,
        fn: Callable[[list[Product], list[Container]], tuple[list[Product], list[Container], T]],
    ) -> T:
        self._seal.ring()
        path = self._path(uid)

        async def work(tx: DocTx) -> T:
            products, containers, out = fn(*self._open(uid, await tx.get(path)))
            data = {
                "products": [p.model_dump(mode="json") for p in products],
                "containers": [c.model_dump(mode="json") for c in containers],
            }
            if not products and not containers:
                tx.delete(path)
                return out
            tx.set(
                path,
                {
                    "uid": uid,
                    "v": VERSION,
                    "kid": KEY_ID,
                    "n": len(products),
                    "blob": self._seal.seal(f"{PRODUCTS}/{uid}/v1", data),
                    "updated_at": self._now().isoformat(),
                },
            )
            return out

        return await self._docs.transaction(work)

    async def products(self, uid: str) -> list[Product]:
        return (await self._read(uid))[0]

    async def containers(self, uid: str) -> list[Container]:
        return (await self._read(uid))[1]

    async def find(self, uid: str, barcode: str) -> Product | None:
        return next((p for p in await self.products(uid) if p.barcode == barcode), None)

    async def put(self, uid: str, raw: dict[str, Any]) -> Product:
        """A confirmed product: the same barcode (or id) is replaced, else it is added."""
        data = {**raw, "id": raw.get("id") or "pr_" + secrets.token_hex(6)}
        product = Product.model_validate({**data, "updated_at": self._now().isoformat()})

        def fn(
            ps: list[Product], cs: list[Container]
        ) -> tuple[list[Product], list[Container], Product]:
            same = [
                p
                for p in ps
                if p.id == product.id or (product.barcode and p.barcode == product.barcode)
            ]
            rest = [p for p in ps if p not in same]
            if not same and len(rest) >= PRODUCTS_MAX:
                raise LibraryFull("products", PRODUCTS_MAX)
            kept = product.model_copy(update={"id": same[0].id}) if same else product
            return [*rest, kept], cs, kept

        return await self._change(uid, fn)

    async def delete(self, uid: str, pid: str) -> bool:
        if not isinstance(pid, str) or not PRODUCT_ID.match(pid):
            return False

        def fn(
            ps: list[Product], cs: list[Container]
        ) -> tuple[list[Product], list[Container], bool]:
            left = [p for p in ps if p.id != pid]
            return left, cs, len(left) < len(ps)

        return await self._change(uid, fn)

    async def put_container(self, uid: str, raw: dict[str, Any]) -> Container:
        container = Container.model_validate(raw)

        def fn(
            ps: list[Product], cs: list[Container]
        ) -> tuple[list[Product], list[Container], Container]:
            rest = [c for c in cs if c.slot != container.slot]
            return ps, sorted([*rest, container], key=lambda c: c.slot)[:CONTAINERS_MAX], container

        return await self._change(uid, fn)

    async def delete_container(self, uid: str, slot: int) -> bool:
        def fn(
            ps: list[Product], cs: list[Container]
        ) -> tuple[list[Product], list[Container], bool]:
            left = [c for c in cs if c.slot != slot]
            return ps, left, len(left) < len(cs)

        return await self._change(uid, fn)

    async def count(self, uid: str) -> tuple[int, int]:
        """(products, containers)."""
        if not self.sealed:
            return (0, 0)
        ps, cs = await self._read(uid)
        return (len(ps), len(cs))

    async def delete_all(self, uid: str) -> int:
        path = self._path(uid)
        doc = await self._docs.get(path)
        if not doc:
            return 0
        await self._docs.write([Delete(path)])
        return int(doc.get("n", 0))

    async def export(self, uid: str) -> dict[str, Any]:
        if not self.sealed:
            return {"products": [], "containers": []}
        ps, cs = await self._read(uid)
        return {
            "products": [p.model_dump(mode="json") for p in ps],
            "containers": [c.model_dump(mode="json") for c in cs],
        }


__all__ = [
    "DISHES",
    "KEEP_DAYS",
    "KEEP_DAYS_RANGE",
    "KITCHEN_PURPOSE",
    "MEALS",
    "MEALS_PURPOSE",
    "PRODUCTS",
    "DishStore",
    "LibraryFull",
    "MealDayFull",
    "MealStore",
    "MealsOff",
    "MealsUnavailable",
    "ProductStore",
    "TooLarge",
]
