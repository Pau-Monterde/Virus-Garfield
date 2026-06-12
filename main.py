import sys
import random
import math
from PySide6 import QtCore, QtGui, QtWidgets

class FollowSprite(QtWidgets.QWidget):
    def __init__(self, image_path, offset=(16,16), speed=40, update_ms=15, parent=None):
        super().__init__(parent, QtCore.Qt.WindowType.Tool)  # Qt.Tool para no aparecer en la barra de tareas
        self.setWindowFlags(
            QtCore.Qt.WindowType.FramelessWindowHint
            | QtCore.Qt.WindowType.WindowStaysOnTopHint
            | QtCore.Qt.WindowType.Tool
        )
        # Permitir fondo translúcido (para PNG con alpha)
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_TranslucentBackground, True)
        # Evitar que la ventana reciba foco al aparecer (mejora la experiencia)
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_ShowWithoutActivating, True)

        self.pixmap = QtGui.QPixmap(image_path)
        if self.pixmap.isNull():
            raise FileNotFoundError(f"No se pudo cargar la imagen: {image_path}")

        self.label = QtWidgets.QLabel(self)
        self.label.setPixmap(self.pixmap)
        self.label.setAttribute(QtCore.Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)

        # Ajusta tamaño del widget al de la imagen
        self.resize(self.pixmap.size())
        self.setFixedSize(self.pixmap.size())

        # Offset relativo al cursor
        self.offset = QtCore.QPoint(*offset)

        # Velocidad de movimiento del sprite (modera el movimiento)
        self.speed = speed

        # Timer para seguir al cursor de manera moderada
        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self.follow_cursor)
        self.timer.start(update_ms)  # cada X ms

        # Posición inicial aleatoria cerca del cursor
        cursor_pos = QtGui.QCursor.pos()
        self.set_initial_position(cursor_pos)

        # Mostrar la ventana sin activarla
        self.show()

    def set_initial_position(self, cursor_pos):
        # Coloca el sprite a una distancia aleatoria pero cerca del cursor
        x_offset = random.randint(-1000, 1000)
        y_offset = random.randint(-1000, 1000)
        self.move(cursor_pos + QtCore.QPoint(x_offset, y_offset))

    def follow_cursor(self):
        # Obtener la posición global del cursor
        cursor_pos = QtGui.QCursor.pos()
        current_pos = self.pos()

        # Calcular la distancia al cursor
        delta_x = cursor_pos.x() - current_pos.x()
        delta_y = cursor_pos.y() - current_pos.y()

        # Calcular el ángulo para mover el sprite en dirección del cursor
        angle = math.atan2(delta_y, delta_x)
        dx = math.cos(angle) * self.speed
        dy = math.sin(angle) * self.speed

        # Mover el sprite moderadamente hacia el cursor
        new_pos = self.pos() + QtCore.QPoint(dx, dy)

        # Ajustar la posición del sprite
        self.move(new_pos)

        # Verificar si el sprite está lo suficientemente cerca del cursor para considerar un "toque"
        if abs(delta_x) < self.speed and abs(delta_y) < self.speed:
            self.on_touch_cursor()

    def on_touch_cursor(self):
        # Cuando el sprite toca el cursor, crear uno nuevo en una posición aleatoria cerca del cursor
        new_sprite = FollowSprite(self.pixmap, offset=(20, 20), speed=self.speed, update_ms=12, parent=self)
        print(f"Nuevo sprite creado en: {new_sprite.pos()}")

    def mousePressEvent(self, event: QtGui.QMouseEvent):
        # Detectar clics (izquierdo)
        if event.button() == QtCore.Qt.MouseButton.LeftButton:
            # Crear un nuevo sprite al hacer clic en el sprite
            self.on_touch_cursor()
        event.accept()

def main():
    app = QtWidgets.QApplication(sys.argv)

    # Path a la imagen (cambia por la tuya)
    IMAGE_PATH = "sprite.png"

    try:
        # Crear el primer sprite cerca del cursor con velocidad 20 (cuádruple de la velocidad original)
        overlay = FollowSprite(IMAGE_PATH, offset=(20, 20), speed=5, update_ms=15)
    except FileNotFoundError as e:
        QtWidgets.QMessageBox.critical(None, "Error", str(e))
        return 1

    return app.exec()

if __name__ == "__main__":
    sys.exit(main())

