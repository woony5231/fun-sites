# fun-sites (신기한 웹사이트 은하)

전 세계의 재미있고 신기한 웹사이트를 소개하는 페이지(`index.html`) + 사이트별 클릭수를 세는 작은 서버(`server.py`).

## 구조
- `server.py`: 파이썬 기본 라이브러리만 사용. `/`·`/index.html`만 내보내고 다른 파일은 404
- 클릭수 API: `GET /api/clicks`, `POST /api/click` 본문 `{"u":"사이트주소"}`
- 저장: SQLite `data/clicks.db` (git 제외). index.html 목록에 있는 주소만 인정, 같은 IP·같은 사이트는 60초에 1회
- IP는 메모리에서 60초 제한용으로만 쓰고 저장·로그하지 않음. Cloudflare Tunnel 뒤에선 `CF-Connecting-IP` 사용
- API가 없으면(Artifact·파일로 열 때) 클릭수 표시와 인기순 버튼이 숨겨짐

## 배포 환경 (노트20 Termux 홈서버)
- 위치: `~/apps/fun-sites`, `~/bin/autodeploy.sh`가 5분마다 git pull 후 `bash ./start.sh` 실행
- 실행: tmux 세션 `fun-sites`에서 `python server.py` (기본 127.0.0.1:8000, 환경변수 HOST/PORT로 변경 가능)
- 포트: 8000, **127.0.0.1에만 바인딩**. 외부 공개는 Cloudflare Tunnel로만
- `.env` 없음(비밀값 없음). `data/`는 서버에만 있으니 지우면 클릭수가 0으로 초기화됨
- Termux 제약: Docker·systemd·sudo 없음. `tmux kill-session`은 반드시 `-t =fun-sites`

## 확인
- 노트20: `tmux ls; curl -s 127.0.0.1:8000 | head -5; curl -s 127.0.0.1:8000/api/clicks`
- PC: `ssh -L 8000:localhost:8000 note20` 후 http://localhost:8000
