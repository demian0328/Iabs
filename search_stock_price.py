"""키움증권 Open API+로 특정 종목의 주가를 검색해서 보여주는 CLI.

사용법:
    python search_stock_price.py 005930          # 종목코드로 조회
    python search_stock_price.py --name 삼성전자   # 종목명으로 조회

주의: Windows + 32bit Python + 키움 Open API+ 설치 및 로그인 가능한
계정이 있어야 실행된다.
"""

import argparse
import sys

from kiwoom_api import Kiwoom


def parse_args():
    parser = argparse.ArgumentParser(description="키움증권 Open API+ 주가 조회")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("code", nargs="?", help="종목코드 (예: 005930)")
    group.add_argument("--name", help="종목명 (예: 삼성전자)")
    return parser.parse_args()


def format_price(info):
    lines = [
        f"종목명   : {info['종목명']}",
        f"현재가   : {abs(int(info['현재가'])):,}원",
        f"전일대비 : {int(info['전일대비']):+,}원",
        f"등락율   : {info['등락율']}%",
        f"거래량   : {int(info['거래량']):,}주",
        f"시가     : {abs(int(info['시가'])):,}원",
        f"고가     : {abs(int(info['고가'])):,}원",
        f"저가     : {abs(int(info['저가'])):,}원",
    ]
    return "\n".join(lines)


def main():
    args = parse_args()

    kiwoom = Kiwoom()
    kiwoom.comm_connect()

    code = args.code
    if args.name:
        code = kiwoom.get_code_by_name(args.name)
        if code is None:
            print(f"'{args.name}'에 해당하는 종목을 찾을 수 없습니다.")
            sys.exit(1)

    info = kiwoom.get_stock_info(code)
    if not info:
        print(f"'{code}' 종목 정보를 가져오지 못했습니다.")
        sys.exit(1)

    print(f"[종목코드: {code}]")
    print(format_price(info))


if __name__ == "__main__":
    main()
