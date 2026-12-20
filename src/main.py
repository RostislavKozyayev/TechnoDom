import os
import sys
from datetime import date

from PyQt6.QtCore import QDate, Qt
from PyQt6.QtGui import QFont, QPixmap
from PyQt6.QtWidgets import (
    QApplication,
    QComboBox,
    QDateEdit,
    QDialog,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QStyleFactory,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

import db

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

APP_STYLE = """
QWidget {
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
    color: #1e293b;
}
QMainWindow, QDialog {
    background-color: #f1f5f9;
}
QTabWidget::pane {
    border: 1px solid #cbd5e1;
    background-color: #ffffff;
    border-radius: 6px;
}
QTabBar::tab {
    background-color: #e2e8f0;
    color: #475569;
    padding: 8px 20px;
    margin-right: 4px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    font-weight: bold;
}
QTabBar::tab:selected {
    background-color: #ffffff;
    color: #2563eb;
    border: 1px solid #cbd5e1;
    border-bottom: none;
}
QPushButton {
    background-color: #2563eb;
    color: #ffffff;
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #1d4ed8;
}
QPushButton#SuccessBtn {
    background-color: #16a34a;
}
QPushButton#SuccessBtn:hover {
    background-color: #15803d;
}
QPushButton#DangerBtn {
    background-color: #dc2626;
}
QPushButton#DangerBtn:hover {
    background-color: #b91c1c;
}
QPushButton#SecondaryBtn {
    background-color: #64748b;
}
QPushButton#SecondaryBtn:hover {
    background-color: #475569;
}
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDateEdit, QTextEdit {
    background-color: #ffffff;
    color: #1e293b;
    border: 1.5px solid #94a3b8;
    border-radius: 6px;
    padding: 6px 10px;
}
QLineEdit:hover, QComboBox:hover, QSpinBox:hover, QDoubleSpinBox:hover, QDateEdit:hover, QTextEdit:hover {
    border: 1.5px solid #64748b;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QDateEdit:focus, QTextEdit:focus {
    border: 1.5px solid #2563eb;
}
QComboBox {
    background-color: #f8fafc;
    font-weight: 500;
}
QComboBox::drop-down {
    border-left: 1px solid #cbd5e1;
    width: 24px;
}
QComboBox QAbstractItemView {
    background-color: #ffffff;
    color: #1e293b;
    border: 1.5px solid #2563eb;
    border-radius: 4px;
    padding: 4px;
    selection-background-color: #dbeafe;
    selection-color: #1e3a8a;
    outline: 0;
}
QTableWidget {
    background-color: #ffffff;
    alternate-background-color: #f8fafc;
    color: #1e293b;
    gridline-color: #e2e8f0;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    selection-background-color: #dbeafe;
    selection-color: #1e3a8a;
}
QHeaderView::section {
    background-color: #f8fafc;
    color: #334155;
    font-weight: bold;
    padding: 8px;
    border: none;
    border-bottom: 2px solid #cbd5e1;
}
/* Светлый современный скроллбар */
QScrollBar:vertical {
    background: #f1f5f9;
    width: 10px;
    margin: 2px;
    border-radius: 5px;
}
QScrollBar::handle:vertical {
    background: #cbd5e1;
    min-height: 28px;
    border-radius: 5px;
}
QScrollBar::handle:vertical:hover {
    background: #94a3b8;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
QScrollBar:horizontal {
    background: #f1f5f9;
    height: 10px;
    margin: 2px;
    border-radius: 5px;
}
QScrollBar::handle:horizontal {
    background: #cbd5e1;
    min-width: 28px;
    border-radius: 5px;
}
QScrollBar::handle:horizontal:hover {
    background: #94a3b8;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}
"""


class LoginWindow(QDialog):
    def __init__(self):
        super().__init__()
        self.user = None
        self.setWindowTitle("ООО «ТехноДом» — Авторизация")
        self.setFixedSize(380, 300)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(24, 20, 24, 20)

        logo_lbl = QLabel()
        logo_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_path = os.path.join(ASSETS_DIR, "logo.png")
        if os.path.exists(logo_path):
            logo_lbl.setPixmap(QPixmap(logo_path))
            layout.addWidget(logo_lbl)

        title = QLabel("Вход в информационную систему")
        title.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(10)
        self.login_input = QLineEdit()
        self.login_input.setPlaceholderText("Введите логин")
        self.pass_input = QLineEdit()
        self.pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.pass_input.setPlaceholderText("Введите пароль")
        form.addRow("Логин:", self.login_input)
        form.addRow("Пароль:", self.pass_input)
        layout.addLayout(form)

        btn_login = QPushButton("Войти")
        btn_login.clicked.connect(self.handle_login)
        btn_guest = QPushButton("Войти как гость")
        btn_guest.setObjectName("SecondaryBtn")
        btn_guest.clicked.connect(self.handle_guest)

        layout.addWidget(btn_login)
        layout.addWidget(btn_guest)

    def handle_login(self):
        try:
            user = db.authenticate(
                self.login_input.text().strip(), self.pass_input.text()
            )
            if user:
                self.user = user
                self.accept()
            else:
                QMessageBox.warning(self, "Ошибка входа", "Неверный логин или пароль.")
        except Exception as e:
            QMessageBox.critical(
                self, "Ошибка БД", f"Не удалось подключиться к базе данных:\n{e}"
            )

    def handle_guest(self):
        self.user = db.get_guest_user()
        self.accept()


class ProductDialog(QDialog):
    def __init__(self, user: dict, dicts: dict, product: dict | None = None):
        super().__init__()
        self.user = user
        self.dicts = dicts
        self.product = product
        self.image_filename = product["image_path"] if product else "picture.png"

        self.setWindowTitle("Редактирование товара" if product else "Добавление товара")
        self.setMinimumWidth(480)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)

        header_lbl = QLabel("Карточка товара")
        header_lbl.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        layout.addWidget(header_lbl)

        form = QFormLayout()
        form.setSpacing(8)

        self.article_edit = QLineEdit(product["article"] if product else "")
        self.name_edit = QLineEdit(product["name"] if product else "")
        self.desc_edit = QTextEdit(product["description"] or "" if product else "")
        self.desc_edit.setMaximumHeight(65)

        self.cat_combo = QComboBox()
        for c in dicts["categories"]:
            self.cat_combo.addItem(c["name"], c["id"])

        self.man_combo = QComboBox()
        for m in dicts["manufacturers"]:
            self.man_combo.addItem(f"{m['name']} ({m['country']})", m["id"])

        self.sup_combo = QComboBox()
        for s in dicts["suppliers"]:
            self.sup_combo.addItem(s["name"], s["id"])

        self.price_spin = QDoubleSpinBox()
        self.price_spin.setRange(-1000000, 10000000)
        self.price_spin.setDecimals(2)
        self.price_spin.setValue(float(product["price"]) if product else 1000.0)

        self.unit_edit = QLineEdit(product["unit"] if product else "шт.")

        self.stock_spin = QSpinBox()
        self.stock_spin.setRange(-100, 100000)
        self.stock_spin.setValue(int(product["stock"]) if product else 10)

        self.disc_spin = QSpinBox()
        self.disc_spin.setRange(-10, 100)
        self.disc_spin.setValue(int(product["discount"]) if product else 0)

        self.img_label = QLabel(self.image_filename)
        btn_img = QPushButton("Выбрать файл...")
        btn_img.setObjectName("SecondaryBtn")
        btn_img.clicked.connect(self.choose_image)
        img_row = QHBoxLayout()
        img_row.addWidget(self.img_label)
        img_row.addWidget(btn_img)

        if product:
            self._set_combo(self.cat_combo, product["category_id"])
            self._set_combo(self.man_combo, product["manufacturer_id"])
            self._set_combo(self.sup_combo, product["supplier_id"])

        form.addRow("Артикул *:", self.article_edit)
        form.addRow("Наименование *:", self.name_edit)
        form.addRow("Описание:", self.desc_edit)
        form.addRow("Категория *:", self.cat_combo)
        form.addRow("Производитель *:", self.man_combo)
        form.addRow("Поставщик *:", self.sup_combo)
        form.addRow("Цена (руб.) *:", self.price_spin)
        form.addRow("Ед. измерения:", self.unit_edit)
        form.addRow("Остаток на складе:", self.stock_spin)
        form.addRow("Скидка (%):", self.disc_spin)
        form.addRow("Изображение:", img_row)
        layout.addLayout(form)

        btns = QHBoxLayout()
        btn_save = QPushButton("Сохранить")
        btn_save.setObjectName("SuccessBtn")
        btn_save.clicked.connect(self.save)
        btn_cancel = QPushButton("Отмена")
        btn_cancel.setObjectName("SecondaryBtn")
        btn_cancel.clicked.connect(self.reject)
        btns.addWidget(btn_save)
        btns.addWidget(btn_cancel)
        layout.addLayout(btns)

    def _set_combo(self, combo: QComboBox, val):
        idx = combo.findData(val)
        if idx >= 0:
            combo.setCurrentIndex(idx)

    def choose_image(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Выберите изображение", "", "Images (*.png *.jpg *.jpeg)"
        )
        if path:
            fname = os.path.basename(path)
            dest = os.path.join(ASSETS_DIR, fname)
            if os.path.abspath(path) != os.path.abspath(dest):
                os.makedirs(ASSETS_DIR, exist_ok=True)
                with open(path, "rb") as src_f, open(dest, "wb") as dst_f:
                    dst_f.write(src_f.read())
            self.image_filename = fname
            self.img_label.setText(fname)

    def save(self):
        data = {
            "article": self.article_edit.text(),
            "name": self.name_edit.text(),
            "description": self.desc_edit.toPlainText(),
            "category_id": self.cat_combo.currentData(),
            "manufacturer_id": self.man_combo.currentData(),
            "supplier_id": self.sup_combo.currentData(),
            "price": self.price_spin.value(),
            "unit": self.unit_edit.text(),
            "stock": self.stock_spin.value(),
            "discount": self.disc_spin.value(),
            "image_path": self.image_filename,
        }
        try:
            db.save_product(
                self.user, data, self.product["id"] if self.product else None
            )
            self.accept()
        except (db.ValidationErrorApp, db.PermissionErrorApp) as e:
            QMessageBox.warning(self, "Ошибка проверки", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Ошибка БД", str(e))


class OrderDialog(QDialog):
    def __init__(
        self, user: dict, dicts: dict, products: list[dict], order: dict | None = None
    ):
        super().__init__()
        self.user = user
        self.dicts = dicts
        self.products = products
        self.order = order
        self.items_list = []

        if order:
            for it in order["items"]:
                self.items_list.append(
                    {
                        "product_id": it["product_id"],
                        "product_name": it["product_name"],
                        "quantity": it["quantity"],
                        "price_at_order": float(it["price_at_order"]),
                        "discount": int(it["product_discount"]),
                    }
                )

        self.setWindowTitle("Редактирование заказа" if order else "Новый заказ")
        self.setMinimumSize(700, 560)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)

        header_lbl = QLabel("Оформление заказа")
        header_lbl.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        layout.addWidget(header_lbl)

        form = QFormLayout()
        form.setSpacing(8)

        self.num_edit = QLineEdit(
            order["order_number"] if order else f"ORD-{date.today().strftime('%H%M%S')}"
        )

        self.client_combo = QComboBox()
        for c in dicts["clients"]:
            self.client_combo.addItem(f"{c['full_name']} ({c['login']})", c["id"])
        self.client_combo.currentIndexChanged.connect(self.recalculate_totals)

        self.pickup_combo = QComboBox()
        for p in dicts["pickup_points"]:
            self.pickup_combo.addItem(p["address"], p["id"])

        self.order_date_edit = QDateEdit(QDate.currentDate())
        self.order_date_edit.setCalendarPopup(True)

        self.deliv_date_edit = QDateEdit(QDate.currentDate().addDays(3))
        self.deliv_date_edit.setCalendarPopup(True)

        self.status_combo = QComboBox()
        self.status_combo.addItems(
            ["Новый", "В обработке", "Готов к выдаче", "Выдан", "Отменён"]
        )

        if order:
            idx_c = self.client_combo.findData(order["user_id"])
            if idx_c >= 0:
                self.client_combo.setCurrentIndex(idx_c)
            idx_p = self.pickup_combo.findData(order["pickup_id"])
            if idx_p >= 0:
                self.pickup_combo.setCurrentIndex(idx_p)
            self.order_date_edit.setDate(
                QDate.fromString(str(order["order_date"]), "yyyy-MM-dd")
            )
            self.deliv_date_edit.setDate(
                QDate.fromString(str(order["delivery_date"]), "yyyy-MM-dd")
            )
            self.status_combo.setCurrentText(order["status"])

        form.addRow("Номер заказа *:", self.num_edit)
        form.addRow("Клиент *:", self.client_combo)
        form.addRow("Пункт выдачи *:", self.pickup_combo)
        form.addRow("Дата заказа:", self.order_date_edit)
        form.addRow("Плановая дата выдачи:", self.deliv_date_edit)
        form.addRow("Статус *:", self.status_combo)
        layout.addLayout(form)

        add_row = QHBoxLayout()
        self.prod_combo = QComboBox()
        for pr in products:
            self.prod_combo.addItem(
                f"[{pr['article']}] {pr['name']} — {pr['price']} руб. (скидка {pr['discount']}%)",
                pr,
            )

        self.qty_spin = QSpinBox()
        self.qty_spin.setRange(1, 1000)

        btn_add_item = QPushButton("+ Добавить позицию")
        btn_add_item.clicked.connect(self.add_item)

        add_row.addWidget(self.prod_combo, 4)
        add_row.addWidget(self.qty_spin, 1)
        add_row.addWidget(btn_add_item, 2)
        layout.addLayout(add_row)

        self.items_table = QTableWidget(0, 5)
        self.items_table.setHorizontalHeaderLabels(
            ["Товар", "Кол-во", "Цена фиксации", "Скидка", "Действие"]
        )
        self.items_table.setAlternatingRowColors(True)
        self.items_table.verticalHeader().setVisible(False)
        self.items_table.verticalHeader().setDefaultSectionSize(38)

        ih = self.items_table.horizontalHeader()
        ih.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        ih.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        self.items_table.setColumnWidth(1, 75)
        ih.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.items_table.setColumnWidth(2, 115)
        ih.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.items_table.setColumnWidth(3, 75)
        ih.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        self.items_table.setColumnWidth(4, 85)
        layout.addWidget(self.items_table)

        self.summary_label = QLabel()
        self.summary_label.setStyleSheet(
            "background-color: #dbeafe; color: #1e3a8a; padding: 10px; "
            "border: 1px solid #93c5fd; border-radius: 6px; font-weight: bold;"
        )
        layout.addWidget(self.summary_label)

        btns = QHBoxLayout()
        btn_save = QPushButton("Сохранить заказ")
        btn_save.setObjectName("SuccessBtn")
        btn_save.clicked.connect(self.save)
        btn_cancel = QPushButton("Отмена")
        btn_cancel.setObjectName("SecondaryBtn")
        btn_cancel.clicked.connect(self.reject)
        btns.addWidget(btn_save)
        btns.addWidget(btn_cancel)
        layout.addLayout(btns)

        self.refresh_items_table()

    def add_item(self):
        pr = self.prod_combo.currentData()
        if not pr:
            return
        qty = self.qty_spin.value()
        for existing in self.items_list:
            if existing["product_id"] == pr["id"]:
                existing["quantity"] += qty
                self.refresh_items_table()
                return
        self.items_list.append(
            {
                "product_id": pr["id"],
                "product_name": pr["name"],
                "quantity": qty,
                "price_at_order": float(pr["price"]),
                "discount": int(pr["discount"]),
            }
        )
        self.refresh_items_table()

    def remove_item(self, index: int):
        self.items_list.pop(index)
        self.refresh_items_table()

    def refresh_items_table(self):
        self.items_table.setRowCount(len(self.items_list))
        for row, it in enumerate(self.items_list):
            self.items_table.setItem(row, 0, QTableWidgetItem(it["product_name"]))

            q_item = QTableWidgetItem(str(it["quantity"]))
            q_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.items_table.setItem(row, 1, q_item)

            p_item = QTableWidgetItem(f"{it['price_at_order']:.2f} ₽")
            p_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.items_table.setItem(row, 2, p_item)

            d_item = QTableWidgetItem(f"{it['discount']}%")
            d_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.items_table.setItem(row, 3, d_item)

            btn_del = QPushButton("Удалить")
            btn_del.setObjectName("DangerBtn")
            btn_del.setStyleSheet("padding: 4px 8px;")
            btn_del.clicked.connect(lambda _, r=row: self.remove_item(r))
            self.items_table.setCellWidget(row, 4, btn_del)

        self.recalculate_totals()

    def recalculate_totals(self):
        client_id = self.client_combo.currentData()
        if not client_id:
            return
        items_sum = sum(
            it["quantity"] * it["price_at_order"] * (1 - it["discount"] / 100.0)
            for it in self.items_list
        )
        items_sum = round(items_sum, 2)
        prev_sum = db.get_previous_orders_sum(
            client_id, self.order["id"] if self.order else None
        )
        p_percent, p_amount, total = db.calculate_personal_discount(prev_sum, items_sum)
        self.summary_label.setText(
            f"Сумма предыдущих заказов клиента: {prev_sum:.2f} руб.  |  "
            f"Сумма товаров: {items_sum:.2f} руб.\n"
            f"Персональная скидка: {p_percent}% (-{p_amount:.2f} руб.)  |  "
            f"ИТОГО К ОПЛАТЕ: {total:.2f} руб."
        )

    def save(self):
        order_data = {
            "order_number": self.num_edit.text(),
            "user_id": self.client_combo.currentData(),
            "pickup_id": self.pickup_combo.currentData(),
            "order_date": self.order_date_edit.date().toString("yyyy-MM-dd"),
            "delivery_date": self.deliv_date_edit.date().toString("yyyy-MM-dd"),
            "status": self.status_combo.currentText(),
        }
        try:
            db.save_order(
                self.user,
                order_data,
                self.items_list,
                self.order["id"] if self.order else None,
            )
            self.accept()
        except (db.ValidationErrorApp, db.PermissionErrorApp) as e:
            QMessageBox.warning(self, "Ошибка проверки", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Ошибка БД", str(e))


class MainWindow(QMainWindow):
    def __init__(self, user: dict):
        super().__init__()
        self.user = user
        self.dicts = db.get_dictionaries()
        self.setWindowTitle(f"ООО «ТехноДом» — {user['full_name']} ({user['role']})")
        self.resize(1200, 720)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setSpacing(12)
        main_layout.setContentsMargins(16, 14, 16, 16)

        # Шапка с логотипом (п. 2.1 и п. 3.7)
        header = QHBoxLayout()
        logo_lbl = QLabel()
        logo_path = os.path.join(ASSETS_DIR, "logo.png")
        if os.path.exists(logo_path):
            logo_lbl.setPixmap(
                QPixmap(logo_path).scaledToHeight(
                    42, Qt.TransformationMode.SmoothTransformation
                )
            )
            header.addWidget(logo_lbl)

        lbl_brand = QLabel("Информационная система учёта товаров и заказов")
        lbl_brand.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))

        lbl_user = QLabel(f"Пользователь: {user['full_name']}  |  Роль: {user['role']}")
        lbl_user.setStyleSheet("color: #475569; font-weight: bold;")

        btn_logout = QPushButton("Сменить пользователя")
        btn_logout.setObjectName("SecondaryBtn")
        btn_logout.clicked.connect(self.logout)

        header.addWidget(lbl_brand)
        header.addStretch()
        header.addWidget(lbl_user)
        header.addWidget(btn_logout)
        main_layout.addLayout(header)

        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)

        self.init_catalog_tab()
        if user["role"] != "Гость":
            self.init_orders_tab()

    def logout(self):
        self.close()
        login = LoginWindow()
        if login.exec() == QDialog.DialogCode.Accepted:
            self.new_win = MainWindow(login.user)
            self.new_win.show()

    # --- ВКЛАДКА КАТАЛОГ ---
    def init_catalog_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(10)
        layout.setContentsMargins(12, 12, 12, 12)

        filters = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Поиск по артикулу или названию...")
        self.search_input.textChanged.connect(self.load_catalog)

        self.cat_filter = QComboBox()
        self.cat_filter.addItem("Все категории", None)
        for c in self.dicts["categories"]:
            self.cat_filter.addItem(c["name"], c["id"])
        self.cat_filter.currentIndexChanged.connect(self.load_catalog)

        self.man_filter = QComboBox()
        self.man_filter.addItem("Все производители", None)
        for m in self.dicts["manufacturers"]:
            self.man_filter.addItem(m["name"], m["id"])
        self.man_filter.currentIndexChanged.connect(self.load_catalog)

        self.sort_combo = QComboBox()
        self.sort_combo.addItem("Название (А–Я)", "name_asc")
        self.sort_combo.addItem("Название (Я–А)", "name_desc")
        self.sort_combo.addItem("Цена (по возрастанию)", "price_asc")
        self.sort_combo.addItem("Цена (по убыванию)", "price_desc")
        self.sort_combo.addItem("Остаток (по возрастанию)", "stock_asc")
        self.sort_combo.addItem("Остаток (по убыванию)", "stock_desc")
        self.sort_combo.currentIndexChanged.connect(self.load_catalog)

        filters.addWidget(self.search_input, 3)
        filters.addWidget(self.cat_filter, 2)
        filters.addWidget(self.man_filter, 2)
        filters.addWidget(self.sort_combo, 2)
        layout.addLayout(filters)

        if self.user["role"] in ["Менеджер", "Администратор"]:
            actions = QHBoxLayout()
            btn_add = QPushButton("+ Добавить товар")
            btn_add.setObjectName("SuccessBtn")
            btn_add.clicked.connect(self.add_product)

            btn_edit = QPushButton("Редактировать выбранный")
            btn_edit.clicked.connect(self.edit_product)

            actions.addWidget(btn_add)
            actions.addWidget(btn_edit)

            if self.user["role"] == "Администратор":
                btn_del = QPushButton("Удалить товар")
                btn_del.setObjectName("DangerBtn")
                btn_del.clicked.connect(self.delete_product)
                actions.addWidget(btn_del)

            actions.addStretch()
            layout.addLayout(actions)

        self.empty_label = QLabel("По заданным условиям товары не найдены")
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_label.setStyleSheet(
            "font-size: 15px; color: #64748b; padding: 30px;"
        )
        self.empty_label.hide()
        layout.addWidget(self.empty_label)

        self.cat_table = QTableWidget(0, 8)
        self.cat_table.setHorizontalHeaderLabels(
            [
                "Фото",
                "Артикул",
                "Наименование",
                "Категория",
                "Производитель",
                "Цена",
                "Скидка",
                "Остаток",
            ]
        )
        self.cat_table.setAlternatingRowColors(True)
        self.cat_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.cat_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.cat_table.verticalHeader().setVisible(False)
        self.cat_table.verticalHeader().setDefaultSectionSize(66)

        ch = self.cat_table.horizontalHeader()
        ch.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.cat_table.setColumnWidth(0, 76)
        ch.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        self.cat_table.setColumnWidth(1, 90)
        ch.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        ch.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.cat_table.setColumnWidth(3, 210)
        ch.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        self.cat_table.setColumnWidth(4, 130)
        ch.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        self.cat_table.setColumnWidth(5, 115)
        ch.setSectionResizeMode(6, QHeaderView.ResizeMode.Fixed)
        self.cat_table.setColumnWidth(6, 80)
        ch.setSectionResizeMode(7, QHeaderView.ResizeMode.Fixed)
        self.cat_table.setColumnWidth(7, 90)

        layout.addWidget(self.cat_table)
        self.tabs.addTab(tab, "Каталог товаров")
        self.load_catalog()

    def load_catalog(self):
        products = db.get_products(
            search=self.search_input.text(),
            category_id=self.cat_filter.currentData(),
            manufacturer_id=self.man_filter.currentData(),
            sort_by=self.sort_combo.currentData(),
        )
        self.current_products = products

        if not products:
            self.cat_table.hide()
            self.empty_label.show()
            return

        self.empty_label.hide()
        self.cat_table.show()
        self.cat_table.setRowCount(len(products))

        for row, p in enumerate(products):
            lbl_img = QLabel()
            lbl_img.setAlignment(Qt.AlignmentFlag.AlignCenter)
            img_path = os.path.join(ASSETS_DIR, p["image_path"] or "picture.png")
            if not os.path.exists(img_path):
                img_path = os.path.join(ASSETS_DIR, "picture.png")
            if os.path.exists(img_path):
                pix = QPixmap(img_path).scaled(
                    56,
                    56,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
                lbl_img.setPixmap(pix)
            else:
                lbl_img.setText("Нет фото")
            self.cat_table.setCellWidget(row, 0, lbl_img)

            self.cat_table.setItem(row, 2, QTableWidgetItem(p["name"]))
            self.cat_table.setItem(row, 3, QTableWidgetItem(p["category_name"]))
            self.cat_table.setItem(row, 4, QTableWidgetItem(p["manufacturer_name"]))

            for col_idx, val in [
                (1, p["article"]),
                (5, f"{float(p['price']):,.2f} ₽".replace(",", " ")),
                (6, f"-{p['discount']}%" if p["discount"] > 0 else "0%"),
                (7, f"{p['stock']} {p['unit']}"),
            ]:
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if col_idx == 6 and p["discount"] > 0:
                    item.setForeground(Qt.GlobalColor.darkGreen)
                    f = item.font()
                    f.setBold(True)
                    item.setFont(f)
                self.cat_table.setItem(row, col_idx, item)

    def add_product(self):
        dlg = ProductDialog(self.user, self.dicts)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self.load_catalog()

    def edit_product(self):
        row = self.cat_table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Внимание", "Выберите товар в таблице.")
            return
        dlg = ProductDialog(self.user, self.dicts, self.current_products[row])
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self.load_catalog()

    def delete_product(self):
        row = self.cat_table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Внимание", "Выберите товар для удаления.")
            return
        product = self.current_products[row]
        try:
            conn = db.get_connection()
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT COUNT(*) AS cnt FROM order_items WHERE product_id = %s",
                    (product["id"],),
                )
                cnt = cur.fetchone()["cnt"]
            conn.close()

            if cnt > 0:
                QMessageBox.warning(
                    self,
                    "Удаление запрещено",
                    "Нельзя удалить товар: он присутствует в заказах",
                )
                return

            reply = QMessageBox.question(
                self,
                "Подтверждение",
                f"Удалить товар «{product['name']}»?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if reply == QMessageBox.StandardButton.Yes:
                db.delete_product(self.user, product["id"])
                self.load_catalog()
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", str(e))

    # --- ВКЛАДКА ЗАКАЗЫ ---
    def init_orders_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(10)
        layout.setContentsMargins(12, 12, 12, 12)

        if self.user["role"] == "Администратор":
            actions = QHBoxLayout()
            btn_add = QPushButton("+ Оформить заказ")
            btn_add.setObjectName("SuccessBtn")
            btn_add.clicked.connect(self.add_order)

            btn_edit = QPushButton("Редактировать заказ")
            btn_edit.clicked.connect(self.edit_order)

            btn_del = QPushButton("Удалить заказ")
            btn_del.setObjectName("DangerBtn")
            btn_del.clicked.connect(self.delete_order)

            actions.addWidget(btn_add)
            actions.addWidget(btn_edit)
            actions.addWidget(btn_del)
            actions.addStretch()
            layout.addLayout(actions)

        self.ord_table = QTableWidget(0, 9)
        self.ord_table.setHorizontalHeaderLabels(
            [
                "Номер",
                "Клиент",
                "Пункт выдачи",
                "Дата заказа",
                "Дата выдачи",
                "Статус",
                "Состав заказа",
                "Перс. скидка",
                "Итого (руб.)",
            ]
        )
        self.ord_table.setAlternatingRowColors(True)
        self.ord_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.ord_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.ord_table.verticalHeader().setVisible(False)
        self.ord_table.verticalHeader().setDefaultSectionSize(54)

        oh = self.ord_table.horizontalHeader()
        oh.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.ord_table.setColumnWidth(0, 100)
        oh.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        oh.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        oh.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.ord_table.setColumnWidth(3, 95)
        oh.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        self.ord_table.setColumnWidth(4, 95)
        oh.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        self.ord_table.setColumnWidth(5, 115)
        oh.setSectionResizeMode(6, QHeaderView.ResizeMode.Stretch)
        oh.setSectionResizeMode(7, QHeaderView.ResizeMode.ResizeToContents)
        oh.setSectionResizeMode(8, QHeaderView.ResizeMode.Fixed)
        self.ord_table.setColumnWidth(8, 110)

        layout.addWidget(self.ord_table)

        tab_title = "Мои заказы" if self.user["role"] == "Клиент" else "Заказы"
        self.tabs.addTab(tab, tab_title)
        self.load_orders()

    def load_orders(self):
        self.current_orders = db.get_orders(self.user)
        self.ord_table.setRowCount(len(self.current_orders))

        for row, o in enumerate(self.current_orders):
            items_str = "; ".join(
                f"{i['product_name']} x{i['quantity']}" for i in o["items"]
            )
            disc_str = f"{o['personal_discount_percent']}% (-{float(o['personal_discount_amount']):.2f} руб.)"

            self.ord_table.setItem(row, 1, QTableWidgetItem(o["client_name"]))
            self.ord_table.setItem(row, 2, QTableWidgetItem(o["pickup_address"]))
            self.ord_table.setItem(row, 6, QTableWidgetItem(items_str))

            for col_idx, val in [
                (0, o["order_number"]),
                (3, str(o["order_date"])),
                (4, str(o["delivery_date"])),
                (5, o["status"]),
                (7, disc_str),
                (8, f"{float(o['total_amount']):,.2f} ₽".replace(",", " ")),
            ]:
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.ord_table.setItem(row, col_idx, item)

    def add_order(self):
        all_products = db.get_products()
        dlg = OrderDialog(self.user, self.dicts, all_products)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self.load_orders()

    def edit_order(self):
        row = self.ord_table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Внимание", "Выберите заказ в таблице.")
            return
        all_products = db.get_products()
        dlg = OrderDialog(self.user, self.dicts, all_products, self.current_orders[row])
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self.load_orders()

    def delete_order(self):
        row = self.ord_table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Внимание", "Выберите заказ для удаления.")
            return
        order = self.current_orders[row]
        reply = QMessageBox.question(
            self,
            "Подтверждение",
            f"Удалить заказ {order['order_number']} и все его позиции?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            try:
                db.delete_order(self.user, order["id"])
                self.load_orders()
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", str(e))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    if "Fusion" in QStyleFactory.keys():
        app.setStyle("Fusion")
    app.setStyleSheet(APP_STYLE)
    login = LoginWindow()
    if login.exec() == QDialog.DialogCode.Accepted:
        window = MainWindow(login.user)
        window.show()
        sys.exit(app.exec())
