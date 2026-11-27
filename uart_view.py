"""'UART kaydi' sekmesi: kayit dosyasini acar, ozet + bozuk satirlari gosterir."""
import os

from PySide6 import QtWidgets

import uart_log
from views import FileBase


class UartView(FileBase):
    TITLE = "UART kaydı"
    BADGE = ("DOSYA · canlı bağlantı değil", "#9AA6B5")

    def __init__(self):
        super().__init__()
        self.warn = QtWidgets.QLabel("")
        self.warn.setStyleSheet("background:#FFB454; color:#0B1118; font-weight:700;"
                                "padding:6px 10px; border-radius:6px;")
        self.warn.hide()
        self.body.addWidget(self.warn)
        row = QtWidgets.QHBoxLayout()
        panel = QtWidgets.QFrame()
        panel.setObjectName("panel")
        panel.setMaximumWidth(380)
        pv = QtWidgets.QVBoxLayout(panel)
        self.v = {}
        for key, name in (("total", "Toplam satır (boş hariç)"), ("valid", "Geçerli"),
                          ("bad", "Bozuk"), ("blank", "Boş satır"),
                          ("cont", "Süreklilik farkı"), ("ping", "PING sayısı"),
                          ("pong", "PONG sayısı"), ("basladi", "BASLADI sayısı"),
                          ("jumps", "SAY atlaması")):
            r = QtWidgets.QHBoxLayout()
            a = QtWidgets.QLabel(name)
            a.setObjectName("m")
            b = QtWidgets.QLabel("–")
            r.addWidget(a)
            r.addStretch()
            r.addWidget(b)
            pv.addLayout(r)
            self.v[key] = b
        self.note = QtWidgets.QLabel("")
        self.note.setWordWrap(True)
        pv.addWidget(self.note)
        pv.addStretch()
        row.addWidget(panel)
        self.table = QtWidgets.QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Satır", "Neden", "İçerik"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setColumnWidth(1, 430)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        row.addWidget(self.table, 1)
        self.body.addLayout(row, 1)
        self.set_status("Kayıt dosyasını (ör. uart_kayit.txt) açın. Dosya değiştirilmez.")

    def clear(self):
        for lb in self.v.values():
            lb.setText("–")
            lb.setStyleSheet("")
        self.note.setText("")
        self.table.setRowCount(0)
        self.warn.hide()

    def _load(self, path):
        self.clear()
        s = uart_log.analyze_file(path)
        if s.error:
            self.set_status(s.error, error=True)
            return
        if os.path.basename(path).upper().startswith("ORNEK"):
            self.warn.setText("ORNEK dosya: donanım kanıtı değil, gerçek kayıt gibi sunulamaz.")
            self.warn.show()
        v = self.v
        v["total"].setText(str(s.total))
        v["valid"].setText(str(s.valid))
        v["bad"].setText(str(s.bad))
        v["bad"].setStyleSheet("color:#FF6B6B; font-weight:700;" if s.bad else "")
        v["blank"].setText(str(s.blank))
        v["cont"].setText(uart_log.fmt_cont(s))
        v["ping"].setText(str(s.pings))
        v["pong"].setText(str(s.pongs))
        v["basladi"].setText(str(s.kinds["BASLADI"]))
        v["jumps"].setText(str(s.say_jumps))
        self.note.setStyleSheet("")
        if s.cont_diff is None:
            msg = "Süreklilik ölçülmedi (bir kesimde en az 2 geçerli T=<ms>;SAY=<n> satırı gerekir)."
        else:
            msg = ("Fark 2000 ms'den büyük: satır kaçıyor olabilir." if s.cont_warn
                   else "Süreklilik tamam (fark ≤ 2000 ms).")
            if s.cont_warn:
                self.note.setStyleSheet("color:#FFB454; font-weight:700;")
            for i, g in enumerate(s.segments, 1):
                d = "ölçülmedi" if g.diff is None else f"{g.diff} ms"
                msg += f"\nKesim {i}: {g.n} T satırı, fark {d}"
            if len(s.segments) > 1:
                msg += (f"\nKart {len(s.segments) - 1} kez yeniden başlamış (BASLADI / T sıfırlandı). "
                        f"Kural tüm dosyaya tek parça uygulansa {s.cont_whole} ms çıkardı; "
                        "bu yeniden başlatma yüzündendir, satır kaybı değildir.")
        self.note.setText(msg)
        self.table.setRowCount(len(s.bad_lines))
        for i, (no, why, txt) in enumerate(s.bad_lines):
            for j, val in enumerate((str(no), why, txt)):
                self.table.setItem(i, j, QtWidgets.QTableWidgetItem(val))
        self.set_status(f"{s.total} satır okundu · {s.valid} geçerli · {s.bad} bozuk · "
                        f"{s.blank} boş. Dosya değiştirilmedi.")
