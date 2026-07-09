# 키움증권 Open API+ 주가 검색

키움증권 Open API+를 이용해 특정 종목의 현재가/등락률/거래량 등을
조회하는 파이썬 스크립트입니다.

## 실행 환경 요구사항

키움 Open API+는 OCX(ActiveX) 기반이라 아래 조건이 반드시 필요합니다.

- Windows (Linux/Mac 불가)
- **32bit** Python 3.7 ~ 3.9
- [키움 Open API+](https://www.kiwoom.com) 모듈 설치 및 사용 신청
- 영웅문(HTS) 계정 (모의투자 계좌도 가능)

## 설치

```bash
pip install -r requirements.txt
```

## 사용법

```bash
# 종목코드로 조회
python search_stock_price.py 005930

# 종목명으로 조회
python search_stock_price.py --name 삼성전자
```

실행하면 키움 로그인 창이 뜨고, 로그인에 성공하면 조회 결과가
터미널에 출력됩니다.

## 파일 구성

- `kiwoom_api.py`: Open API+ OCX 컨트롤을 감싼 래퍼 클래스 (`Kiwoom`)
- `search_stock_price.py`: 종목코드/종목명으로 주가를 조회하는 CLI
