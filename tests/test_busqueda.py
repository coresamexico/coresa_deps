"""Pruebas sin Frappe: se simula el módulo `frappe` mínimo."""
import importlib
import sys
import types
import unittest
from unittest import mock

PermissionError_ = type("PermissionError", (Exception,), {})


def _frappe(usuario, roles):
    f = types.ModuleType("frappe")
    f.PermissionError = PermissionError_
    f.session = types.SimpleNamespace(user=usuario)
    f.get_roles = lambda: roles
    f.whitelist = lambda **kw: (lambda fn: fn)

    def lanza(texto, exc=Exception):
        raise exc(texto)
    f.throw, f.enqueue = lanza, mock.Mock()
    f.db = types.SimpleNamespace(count=mock.Mock(return_value=7), commit=mock.Mock())
    f._ = lambda t: t
    return f


def _cargar(usuario, roles):
    f = _frappe(usuario, roles)
    gs = types.ModuleType("frappe.utils.global_search")
    gs.rebuild_for_doctype = mock.Mock()
    sys.modules.update({"frappe": f, "frappe.utils": types.ModuleType("frappe.utils"), "frappe.utils.global_search": gs})
    sys.modules.pop("coresa_deps.busqueda", None)
    return importlib.import_module("coresa_deps.busqueda"), f, gs


class PruebaBusqueda(unittest.TestCase):
    def test_vendedora_no_puede(self):
        for roles in (["Sales User", "CORESA Vendedor"], []):
            m, f, _ = _cargar("gianina@coresa.mx", roles)
            with self.assertRaises(PermissionError_):
                m.reconstruir()
            f.enqueue.assert_not_called()

    def test_invitado_no_puede_ni_con_rol(self):
        m, f, _ = _cargar("Guest", ["System Manager"])
        with self.assertRaises(PermissionError_):
            m.reconstruir()

    def test_direccion_encola_los_tres(self):
        for rol in ("Sales Master Manager", "System Manager"):
            m, f, _ = _cargar("direccion@coresa.mx", [rol])
            self.assertEqual(m.reconstruir(), {"encolado": ["Lead", "Contact", "Customer"]})
            args = f.enqueue.call_args
            self.assertEqual(args.args[0], "coresa_deps.busqueda.reconstruir_ahora")
            self.assertEqual(args.kwargs["doctypes"], ["Lead", "Contact", "Customer"])

    def test_trabajo_reconstruye_cada_doctype_y_cuenta(self):
        m, f, gs = _cargar("direccion@coresa.mx", ["System Manager"])
        self.assertEqual(m.reconstruir_ahora(), {"Lead": 7, "Contact": 7, "Customer": 7})
        self.assertEqual([c.args[0] for c in gs.rebuild_for_doctype.call_args_list], ["Lead", "Contact", "Customer"])
        f.db.commit.assert_called_once()


if __name__ == "__main__":
    unittest.main()
