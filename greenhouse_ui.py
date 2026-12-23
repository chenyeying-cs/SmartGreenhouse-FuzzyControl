# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'greenhouse.ui'
##
## Created by: Qt User Interface Compiler version 6.12.1
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QComboBox, QDial, QHeaderView,
    QLCDNumber, QLabel, QMainWindow, QPushButton,
    QSizePolicy, QTableWidget, QTableWidgetItem, QTextBrowser,
    QWidget)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(1200, 720)
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.lblTitle = QLabel(self.centralwidget)
        self.lblTitle.setObjectName(u"lblTitle")
        self.lblTitle.setGeometry(QRect(12, 6, 1176, 30))
        font = QFont()
        font.setPointSize(15)
        font.setBold(True)
        self.lblTitle.setFont(font)
        self.lblTempIn = QLabel(self.centralwidget)
        self.lblTempIn.setObjectName(u"lblTempIn")
        self.lblTempIn.setGeometry(QRect(20, 48, 170, 18))
        self.dialTemp = QDial(self.centralwidget)
        self.dialTemp.setObjectName(u"dialTemp")
        self.dialTemp.setGeometry(QRect(24, 68, 104, 104))
        self.dialTemp.setMinimum(10)
        self.dialTemp.setMaximum(40)
        self.dialTemp.setSingleStep(1)
        self.dialTemp.setPageStep(5)
        self.dialTemp.setValue(31)
        self.lcdTemp = QLCDNumber(self.centralwidget)
        self.lcdTemp.setObjectName(u"lcdTemp")
        self.lcdTemp.setGeometry(QRect(140, 82, 112, 44))
        self.lcdTemp.setDigitCount(3)
        self.lblTempHint = QLabel(self.centralwidget)
        self.lblTempHint.setObjectName(u"lblTempHint")
        self.lblTempHint.setGeometry(QRect(140, 130, 150, 18))
        self.lblHumIn = QLabel(self.centralwidget)
        self.lblHumIn.setObjectName(u"lblHumIn")
        self.lblHumIn.setGeometry(QRect(20, 188, 170, 18))
        self.dialHum = QDial(self.centralwidget)
        self.dialHum.setObjectName(u"dialHum")
        self.dialHum.setGeometry(QRect(24, 208, 104, 104))
        self.dialHum.setMinimum(20)
        self.dialHum.setMaximum(95)
        self.dialHum.setSingleStep(1)
        self.dialHum.setPageStep(5)
        self.dialHum.setValue(86)
        self.lcdHum = QLCDNumber(self.centralwidget)
        self.lcdHum.setObjectName(u"lcdHum")
        self.lcdHum.setGeometry(QRect(140, 222, 112, 44))
        self.lcdHum.setDigitCount(3)
        self.lblHumHint = QLabel(self.centralwidget)
        self.lblHumHint.setObjectName(u"lblHumHint")
        self.lblHumHint.setGeometry(QRect(140, 268, 160, 34))
        self.lblOut = QLabel(self.centralwidget)
        self.lblOut.setObjectName(u"lblOut")
        self.lblOut.setGeometry(QRect(20, 330, 170, 18))
        self.lcdOut = QLCDNumber(self.centralwidget)
        self.lcdOut.setObjectName(u"lcdOut")
        self.lcdOut.setGeometry(QRect(20, 350, 150, 58))
        self.lcdOut.setDigitCount(4)
        self.lblMethodTitle = QLabel(self.centralwidget)
        self.lblMethodTitle.setObjectName(u"lblMethodTitle")
        self.lblMethodTitle.setGeometry(QRect(20, 422, 170, 18))
        self.cbMethod = QComboBox(self.centralwidget)
        self.cbMethod.addItem("")
        self.cbMethod.addItem("")
        self.cbMethod.setObjectName(u"cbMethod")
        self.cbMethod.setGeometry(QRect(20, 442, 272, 28))
        self.btnCalc = QPushButton(self.centralwidget)
        self.btnCalc.setObjectName(u"btnCalc")
        self.btnCalc.setGeometry(QRect(20, 482, 272, 38))
        self.btnAuto = QPushButton(self.centralwidget)
        self.btnAuto.setObjectName(u"btnAuto")
        self.btnAuto.setGeometry(QRect(20, 528, 132, 38))
        self.btnStop = QPushButton(self.centralwidget)
        self.btnStop.setObjectName(u"btnStop")
        self.btnStop.setGeometry(QRect(160, 528, 132, 38))
        self.btnSave = QPushButton(self.centralwidget)
        self.btnSave.setObjectName(u"btnSave")
        self.btnSave.setGeometry(QRect(20, 574, 272, 36))
        self.lblStatus = QLabel(self.centralwidget)
        self.lblStatus.setObjectName(u"lblStatus")
        self.lblStatus.setGeometry(QRect(20, 616, 272, 20))
        self.lblScene = QLabel(self.centralwidget)
        self.lblScene.setObjectName(u"lblScene")
        self.lblScene.setGeometry(QRect(310, 48, 470, 18))
        self.sceneHost = QWidget(self.centralwidget)
        self.sceneHost.setObjectName(u"sceneHost")
        self.sceneHost.setGeometry(QRect(310, 68, 470, 278))
        self.lblChart = QLabel(self.centralwidget)
        self.lblChart.setObjectName(u"lblChart")
        self.lblChart.setGeometry(QRect(310, 352, 470, 18))
        self.chartHost = QWidget(self.centralwidget)
        self.chartHost.setObjectName(u"chartHost")
        self.chartHost.setGeometry(QRect(310, 372, 470, 272))
        self.lblLog = QLabel(self.centralwidget)
        self.lblLog.setObjectName(u"lblLog")
        self.lblLog.setGeometry(QRect(795, 48, 390, 18))
        self.textBrowser = QTextBrowser(self.centralwidget)
        self.textBrowser.setObjectName(u"textBrowser")
        self.textBrowser.setGeometry(QRect(795, 68, 390, 262))
        self.lblRules = QLabel(self.centralwidget)
        self.lblRules.setObjectName(u"lblRules")
        self.lblRules.setGeometry(QRect(795, 334, 390, 18))
        self.tableWidget = QTableWidget(self.centralwidget)
        self.tableWidget.setObjectName(u"tableWidget")
        self.tableWidget.setGeometry(QRect(795, 354, 390, 228))
        self.lblNote = QLabel(self.centralwidget)
        self.lblNote.setObjectName(u"lblNote")
        self.lblNote.setGeometry(QRect(795, 592, 390, 66))
        self.lblNote.setWordWrap(True)
        MainWindow.setCentralWidget(self.centralwidget)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"\u667a\u80fd\u6e29\u5ba4\u5927\u68da\u6a21\u7cca\u63a7\u5236\u7cfb\u7edf", None))
        self.lblTitle.setText(QCoreApplication.translate("MainWindow", u"\u667a\u80fd\u6e29\u5ba4\u5927\u68da\u73af\u5883\u8c03\u63a7\u7cfb\u7edf \u00b7 \u6a21\u7cca\u63a7\u5236", None))
        self.lblTempIn.setText(QCoreApplication.translate("MainWindow", u"\u68da\u5185\u6e29\u5ea6 T\uff08\u2103\uff09", None))
        self.lblTempHint.setText(QCoreApplication.translate("MainWindow", u"\u8bba\u57df 10\uff5e40 \u2103", None))
        self.lblHumIn.setText(QCoreApplication.translate("MainWindow", u"\u68da\u5185\u6e7f\u5ea6 H\uff08%\uff09", None))
        self.lblHumHint.setText(QCoreApplication.translate("MainWindow", u"\u8bba\u57df 20\uff5e95 %\n"
"\u5916\u754c 22 \u2103 / 45 %", None))
        self.lblOut.setText(QCoreApplication.translate("MainWindow", u"\u901a\u98ce\u5f00\u5ea6 u\uff08%\uff09", None))
        self.lblMethodTitle.setText(QCoreApplication.translate("MainWindow", u"\u53bb\u6a21\u7cca\u5316\u65b9\u6cd5", None))
        self.cbMethod.setItemText(0, QCoreApplication.translate("MainWindow", u"\u91cd\u5fc3\u6cd5\uff08\u52a0\u6743\u4e2d\u5fc3\uff0c\u63a8\u8350\uff09", None))
        self.cbMethod.setItemText(1, QCoreApplication.translate("MainWindow", u"\u6700\u5927\u96b6\u5c5e\u5ea6\u6cd5\uff08\u8bfe\u5802\u65b9\u6cd5\uff09", None))

        self.btnCalc.setText(QCoreApplication.translate("MainWindow", u"\u2460 \u5355\u70b9\u8ba1\u7b97\u5e76\u8f93\u51fa\u63a8\u7406\u8fc7\u7a0b", None))
        self.btnAuto.setText(QCoreApplication.translate("MainWindow", u"\u2461 \u542f\u52a8\u81ea\u52a8\u8c03\u8282", None))
        self.btnStop.setText(QCoreApplication.translate("MainWindow", u"\u2462 \u505c\u6b62\u8c03\u8282", None))
        self.btnSave.setText(QCoreApplication.translate("MainWindow", u"\u2463 \u5bfc\u51fa\u8fd0\u884c\u6570\u636e CSV", None))
        self.lblStatus.setText(QCoreApplication.translate("MainWindow", u"\u5c31\u7eea\uff1a\u62d6\u52a8\u65cb\u94ae\u53ef\u624b\u52a8\u7ed9\u5b9a\u5de5\u51b5", None))
        self.lblScene.setText(QCoreApplication.translate("MainWindow", u"\u6e29\u5ba4\u573a\u666f\uff08\u901a\u98ce\u7a97\u968f\u5f00\u5ea6\u5f00\u5408\uff0c\u98ce\u6247\u968f\u5f00\u5ea6\u5347\u901f\uff09", None))
        self.lblChart.setText(QCoreApplication.translate("MainWindow", u"\u5b9e\u65f6\u66f2\u7ebf\uff08\u7ea2\uff1a\u6e29\u5ea6 \u2103\u3000\u84dd\uff1a\u6e7f\u5ea6 %\u3000\u7eff\uff1a\u901a\u98ce\u5f00\u5ea6 %\uff09", None))
        self.lblLog.setText(QCoreApplication.translate("MainWindow", u"\u6a21\u7cca\u63a8\u7406\u8fc7\u7a0b", None))
        self.lblRules.setText(QCoreApplication.translate("MainWindow", u"\u63a7\u5236\u89c4\u5219\u8868\u4e0e\u5b9e\u65f6\u89e6\u53d1\u5f3a\u5ea6", None))
        self.lblNote.setText(QCoreApplication.translate("MainWindow", u"\u63d0\u793a\uff1a\u624b\u52a8\u6a21\u5f0f\u4e0b\u62d6\u52a8\u4e24\u4e2a\u65cb\u94ae\u8bbe\u5b9a\u5de5\u51b5\uff0c\u70b9 \u2460 \u5f97\u5230\u8be5\u70b9\u7684\u63a8\u7406\u7ed3\u8bba\uff1b\n"
"\u81ea\u52a8\u6a21\u5f0f\u4e0b\u7531\u4eff\u771f\u6a21\u578b\u9a71\u52a8\u6e29\u6e7f\u5ea6\u53d8\u5316\uff0c\u63a7\u5236\u5668\u6bcf\u79d2\u7ed9\u51fa\u4e00\u6b21\u5f00\u5ea6\u3002\n"
"\u5bfc\u51fa CSV \u53ef\u7528 Excel \u76f4\u63a5\u6253\u5f00\u3002", None))
    # retranslateUi

