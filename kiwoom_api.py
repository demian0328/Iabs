"""키움증권 Open API+ 연동 래퍼 클래스.

키움 Open API+는 OCX(ActiveX) 컨트롤 기반이라 Windows + 32bit Python
환경에서만 동작한다. 사전에 키움 Open API+ 모듈을 설치하고, 영웅문 계정으로
로그인 가능한 상태여야 한다.
"""

import sys

from PyQt5.QAxContainer import QAxWidget
from PyQt5.QtCore import QEventLoop
from PyQt5.QtWidgets import QApplication

# 코스피/코스닥 시장 구분 코드 (GetCodeListByMarket 인자)
MARKET_KOSPI = "0"
MARKET_KOSDAQ = "10"


class Kiwoom:
    def __init__(self):
        # QAxWidget을 쓰려면 QApplication 인스턴스가 있어야 한다.
        self.app = QApplication.instance() or QApplication(sys.argv)
        self.ocx = QAxWidget("KHOPENAPI.KHOpenAPICtrl.1")

        self._login_loop = None
        self._tr_loop = None
        self.tr_data = {}

        self.ocx.OnEventConnect.connect(self._on_event_connect)
        self.ocx.OnReceiveTrData.connect(self._on_receive_tr_data)

    # ---------- 로그인 ----------
    def comm_connect(self):
        """로그인 창을 띄우고 로그인이 끝날 때까지 대기한다."""
        self.ocx.dynamicCall("CommConnect()")
        self._login_loop = QEventLoop()
        self._login_loop.exec_()

    def _on_event_connect(self, err_code):
        if err_code == 0:
            print("[키움] 로그인 성공")
        else:
            print(f"[키움] 로그인 실패 (에러코드: {err_code})")
        if self._login_loop is not None:
            self._login_loop.exit()

    # ---------- 종목코드/종목명 조회 ----------
    def get_code_by_name(self, name):
        """종목명으로 종목코드를 찾는다. 못 찾으면 None."""
        for market in (MARKET_KOSPI, MARKET_KOSDAQ):
            codes = self.ocx.dynamicCall(
                "GetCodeListByMarket(QString)", market
            ).split(";")
            for code in codes:
                if not code:
                    continue
                master_name = self.ocx.dynamicCall(
                    "GetMasterCodeName(QString)", code
                ).strip()
                if master_name == name:
                    return code
        return None

    # ---------- TR 요청 (opt10001: 주식기본정보요청) ----------
    def set_input_value(self, id_, value):
        self.ocx.dynamicCall("SetInputValue(QString, QString)", id_, value)

    def comm_rq_data(self, rqname, trcode, next_, screen_no):
        self.ocx.dynamicCall(
            "CommRqData(QString, QString, int, QString)",
            rqname, trcode, next_, screen_no,
        )
        self._tr_loop = QEventLoop()
        self._tr_loop.exec_()

    def _comm_get_data(self, trcode, rqname, item_name):
        value = self.ocx.dynamicCall(
            "CommGetData(QString, QString, QString, int, QString)",
            trcode, "", rqname, 0, item_name,
        )
        return value.strip()

    def _on_receive_tr_data(self, screen_no, rqname, trcode, record_name, next_, *args):
        if rqname == "주식기본정보요청":
            self.tr_data = {
                "종목명": self._comm_get_data(trcode, rqname, "종목명"),
                "현재가": self._comm_get_data(trcode, rqname, "현재가"),
                "전일대비": self._comm_get_data(trcode, rqname, "전일대비"),
                "등락율": self._comm_get_data(trcode, rqname, "등락율"),
                "거래량": self._comm_get_data(trcode, rqname, "거래량"),
                "시가": self._comm_get_data(trcode, rqname, "시가"),
                "고가": self._comm_get_data(trcode, rqname, "고가"),
                "저가": self._comm_get_data(trcode, rqname, "저가"),
            }
        if self._tr_loop is not None:
            self._tr_loop.exit()

    def get_stock_info(self, code):
        """종목코드에 대한 기본 시세 정보를 dict로 반환한다."""
        self.set_input_value("종목코드", code)
        self.comm_rq_data("주식기본정보요청", "opt10001", 0, "0101")
        return self.tr_data
