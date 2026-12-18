"""Reconstruye el índice de la barra global (__global_search) para Lead, Contact y Customer.

Solo Dirección. Se llama con POST /api/method/coresa_deps.busqueda.reconstruir (18-dic-2026).
"""
import frappe
from frappe import _

ROLES = frozenset({"Sales Master Manager", "System Manager"})
DOCTYPES = ("Lead", "Contact", "Customer")


def _exigir_direccion():
    if frappe.session.user == "Guest" or not ROLES & set(frappe.get_roles()):
        frappe.throw(_("Solo Direccion puede reconstruir la busqueda global."), frappe.PermissionError)


def reconstruir_ahora(doctypes=DOCTYPES):
    """Trabajo en segundo plano: recorre cada DocType y devuelve cuántas filas quedaron indexadas."""
    from frappe.utils.global_search import rebuild_for_doctype
    filas = {}
    for dt in doctypes:
        rebuild_for_doctype(dt)
        filas[dt] = frappe.db.count("__global_search", {"doctype": dt})
    frappe.db.commit()
    return filas


@frappe.whitelist(methods=["POST"])
def reconstruir():
    _exigir_direccion()
    frappe.enqueue("coresa_deps.busqueda.reconstruir_ahora", queue="long", timeout=3000, doctypes=list(DOCTYPES))
    return {"encolado": list(DOCTYPES)}
