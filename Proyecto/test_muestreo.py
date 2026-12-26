import unittest
from threading import Event
from unittest.mock import Mock, patch

import main
import snapshot_utils
from monitor_procesos import obtener_procesos


class MuestreoTest(unittest.TestCase):
    @patch('monitor_procesos.subprocess.run')
    def test_limite_cuenta_solo_procesos_validos(self, run):
        run.return_value.returncode = 0
        run.return_value.stdout = (
            'PID COMMAND STAT USER %MEM %CPU\n'
            'fila incompleta\n'
            'x error S root 0 9\n'
            '1 mi proceso R root 1.1 8\n'
            '2 tarea S u 0 7\n'
            '3 otra S u 0 6\n'
        )
        filas = obtener_procesos(2)
        self.assertEqual([p['pid'] for p in filas], [1, 2])
        self.assertEqual(filas[0]['nombre'], 'mi proceso')
        self.assertEqual(obtener_procesos(-1), filas)
        self.assertEqual(len(obtener_procesos()), 3)
        run.return_value.returncode = 1
        self.assertEqual(obtener_procesos(), [])

    @patch('monitor_procesos.subprocess.run')
    def test_limite_cero(self, run):
        self.assertEqual(obtener_procesos(0), [])
        run.assert_not_called()

    def test_espera_interrumpible(self):
        for modulo in (main, snapshot_utils):
            evento = Event()
            evento.wait = Mock(side_effect=lambda segundos: evento.set())
            with self.subTest(modulo=modulo), patch.object(modulo, 'capturar_snapshot') as captura, \
                    patch.object(modulo, 'guardar_snapshot'), patch('builtins.print'):
                modulo.hilo_captura_automatica(detener_event=evento)
                captura.assert_called_once()
                evento.wait.assert_called_once_with(30)
