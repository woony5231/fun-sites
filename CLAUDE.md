# fun-sites (신기한 웹사이트 은하)

전 세계의 재미있고 신기한 웹사이트를 소개하는 정적 페이지(`index.html` 한 장).

## 배포 환경 (노트20 Termux 홈서버)
- 위치: `~/apps/fun-sites`, `~/bin/autodeploy.sh`가 5분마다 git pull 후 `bash ./start.sh` 실행
- 실행: tmux 세션 `fun-sites`에서 `python -m http.server 8000 --bind 127.0.0.1`
- 포트: 8000, **127.0.0.1에만 바인딩**. 외부 공개는 Cloudflare Tunnel로만
- `.env` 없음(비밀값 없는 정적 파일)
- Termux 제약: Docker·systemd·sudo 없음. `tmux kill-session`은 반드시 `-t =fun-sites`

## 확인
- 노트20: `tmux ls; curl -s 127.0.0.1:8000 | head -5`
- PC: `ssh -L 8000:localhost:8000 note20` 후 http://localhost:8000
