"""A small finished example. It adds one page, "Recent large gifts", to the CRM.

The CRM finds this folder by itself. It needs two things: TITLE, for the menu, and router, for the pages.
"""
from fastapi import APIRouter, Request

from app import db
from app.web import pages

TITLE = "Recent large gifts"
router = APIRouter()


@router.get("/")
def page(request: Request):
    # Money is in cents, so 500000 is $5,000. Dates are text, so they compare in order.
    gifts = db.query("""select g.*, coalesce(d.org_name, d.first_name || ' ' || d.last_name) as name
                        from gifts g join donors d on d.id = g.donor_id
                        where g.status = 'posted' and g.amount >= ? and g.gift_date >= ?
                        order by g.gift_date desc, g.id""", (500000, "2026-10-01"))
    return pages.TemplateResponse(request, "recent_large_gifts/templates/page.html", {"gifts": gifts})
