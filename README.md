# 교대 시프트 보드

`index.html` 단일 파일. 브라우저에서 바로 열면 동작합니다(서버·네트워크 불필요).

- 4인/3인, 주간/야간, 시프트 보드/카톡 모바일 뷰, 인원 랜덤, 카톡 텍스트 복사, 인쇄(PDF)
- 시간표는 `tools/solve.py`(정수계획법, `pip install 'pulp<3'`)로 계산해 `index.html`의 `PLAN` 상수에 넣었습니다.
  근무 조건을 바꾸면 `solve.py`를 수정해 실행하고, 생성된 `plan.json`으로 `PLAN`을 교체합니다.
- 이름은 `index.html`의 `BASE_NAMES`, `BACKUP`에서 바꿉니다.
