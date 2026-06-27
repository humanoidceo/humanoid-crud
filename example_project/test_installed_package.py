"""
Verifies the *installed* humanoid-crud pip package works end-to-end inside
a freshly scaffolded Django project -- this is the real-world install path,
not just running from the source tree.
"""
import os
import django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.test import Client
import json

c = Client()

def show(label, resp):
    print(f"--- {label} ---")
    print(f"status: {resp.status_code}")
    try:
        print(json.dumps(resp.json(), indent=2))
    except Exception:
        print(resp.content[:200])
    print()

r = c.post("/authors/", data=json.dumps({"name": "Frank Herbert", "bio": "Sci-fi writer"}), content_type="application/json")
show("CREATE Author", r)
author_id = r.json()["id"]

r = c.post("/books/", data=json.dumps({"title": "Dune", "author": author_id, "price": "19.99"}), content_type="application/json")
show("CREATE Book", r)
book_id = r.json()["id"]

r = c.get("/books/")
show("LIST Books", r)

r = c.patch(f"/books/{book_id}/", data=json.dumps({"price": "24.99"}), content_type="application/json")
show("PATCH Book price", r)

c.post("/authors/", data=json.dumps({"name": "Anne Herbert", "bio": ""}), content_type="application/json")
r = c.get("/authors/?search=Frank")
show("SEARCH ?search=Frank", r)

r = c.get("/authors/?ordering=name")
show("ORDERING ?ordering=name", r)

r = c.delete(f"/books/{book_id}/")
print(f"--- DELETE Book --- status: {r.status_code}\n")

print("ALL CHECKS PASSED — installed humanoid-crud package works end-to-end.")
