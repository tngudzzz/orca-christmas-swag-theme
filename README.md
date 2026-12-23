# orca-christmas-swag-theme

눈 내리는 크리스마스 밤 Orca 테마입니다. 전구와 별, 창문 불빛이 깜빡이고, 눈사람이 손을 흔들고, 아이들이 눈싸움을 합니다. 루돌프가 끄는 산타 썰매가 20초마다 달 앞을 지나갑니다. 채팅 입력창 위에는 눈이 쌓였다가 20초마다 흩어집니다.

A Christmas night theme for Orca with falling snow that piles up on the chat input.

![배경 그림: 달 앞을 지나는 산타 썰매와 트리, 눈사람](assets/cover.webp)

채팅 화면에서는 이렇게 은은하게 보입니다(예시로 그린 이미지).

![입력창 위에 눈이 쌓인 채팅 화면 예시](assets/screenshot.webp)

## 사용

1. `orca plugin install tngudzzz/orca-christmas-swag-theme`
2. 설정 → 모양에서 다크 테마와 터미널 다크 테마를 **orca-christmas-swag-theme**으로 선택
3. 설정 → 모양 → 배경 불투명도를 `0.8` 이하로 변경 (`1`이면 배경이 안 보임). Orca가 채팅 화면에서는 배경을 최대 20%까지만 비추므로, 더 낮추면 터미널 쪽만 선명해집니다.

## 입력창 눈의 한계

테마는 입력창 자체를 꾸밀 수 없어서, 배경 영상의 입력창 자리에 눈을 그렸습니다. 왼쪽 사이드바를 연 1920x1080 창에는 **orca-christmas-swag-theme**, 맥북의 1280x800 창에는 **orca-christmas-swag-theme (맥북)** 테마를 쓰세요. 화면을 옮겨도 자동으로 바뀌지 않습니다. 창 크기나 사이드바 폭이 다르면 눈더미가 어긋납니다. 이때는 `tools/render.py`의 `BOX_*` 값을 바꾸고 다시 만드세요.

```sh
python3 -m venv /tmp/snowenv && /tmp/snowenv/bin/pip install numpy pillow   # ffmpeg도 필요
/tmp/snowenv/bin/python tools/render.py all       # 모니터용
/tmp/snowenv/bin/python tools/render.py all mac   # 맥북용(themes/dark-mac.json도 다시 만듦)
orca plugin validate . && orca plugin install .   # orca-plugin.json의 version을 올려야 다시 설치됨
```

## 라이선스

[MIT](LICENSE)
