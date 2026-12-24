# 🎄 orca-christmas-swag-theme

눈 내리는 크리스마스 밤을 배경에 담은 [Orca](https://github.com/stablyai/orca) 다크 테마입니다. 채팅 입력창 위에 눈이 소복이 쌓이고, 산타 썰매가 달 앞을 지나갑니다.

A dark Christmas night theme for Orca. Snow piles up on the chat input while Santa's sleigh crosses the moon.

![움직이는 미리보기: 눈이 내리고 산타 썰매가 달 앞을 지나가는 크리스마스 마을](https://raw.githubusercontent.com/tngudzzz/orca-christmas-swag-theme/media/preview.webp)

## 볼거리

- ❄️ **쌓이는 눈**: 채팅 입력창 위에 눈이 천천히 쌓였다가 20초마다 바람에 흩어집니다.
- 🎅 **산타와 루돌프**: 20초마다 썰매가 금빛 가루를 남기며 달 앞을 지나갑니다.
- ⛄ **눈사람과 아이들**: 눈사람이 손을 흔들고, 아이들이 눈싸움을 합니다.
- ✨ **깜빡이는 불빛**: 트리 꼭대기 별, 전구, 집집마다 창문 불빛이 깜빡입니다.
- 🎨 **크리스마스 색**: 버건디 사이드바, 초록 탭, 금색 강조색에 터미널 색까지 맞췄습니다.

## 실제로 보이는 모습

글이 잘 읽히도록 Orca가 채팅 화면의 배경을 어둡게 덮습니다. 그래서 위 그림보다 은은하게 보입니다. 아래는 예시로 그린 이미지입니다.

![입력창 위에 눈이 쌓이고 배경이 은은하게 비치는 채팅 화면 예시](assets/screenshot.webp)

## 설치

Orca 1.4.254 이상이 필요합니다.

1. 터미널에서 설치합니다.
   ```sh
   orca plugin install tngudzzz/orca-christmas-swag-theme
   ```
2. **설정 → 모양**에서 다크 테마를 창 크기에 맞게 고릅니다.

   | 창 크기 | 다크 테마 |
   |---|---|
   | 1920x1080 모니터 | `christmas-swag-theme` |
   | 1280x800 맥북 | `christmas-swag-theme (맥북)` |

3. 터미널 다크 테마는 `christmas-swag-theme`으로 고릅니다.
4. **배경 불투명도**를 `0.8` 이하로 낮춥니다. `1`이면 배경이 보이지 않습니다. `0.8`보다 더 낮추면 터미널의 배경만 더 선명해집니다.

## 알아둘 점

- 입력창 위의 눈은 배경 영상에 그린 것입니다. 왼쪽 사이드바를 연 상태에 맞췄기 때문에, 창 크기나 사이드바 폭이 다르면 눈의 위치가 어긋날 수 있습니다.
- 화면을 옮겨도 테마가 자동으로 바뀌지 않으니 직접 골라야 합니다.
- 영상은 Orca 창을 보고 있을 때만 움직입니다. 시스템에서 동작 줄이기를 켜면 멈춘 그림으로 보입니다.

## 직접 고치기

배경은 `tools/render.py`가 그립니다. 눈의 위치를 내 창에 맞추려면 이 파일의 `BOX_*` 값을 바꾸고 다시 만드세요. `ffmpeg`가 필요합니다.

```sh
python3 -m venv /tmp/snowenv && /tmp/snowenv/bin/pip install numpy pillow
/tmp/snowenv/bin/python tools/render.py all       # 모니터용
/tmp/snowenv/bin/python tools/render.py all mac   # 맥북용 (themes/dark-mac.json도 다시 만듦)
orca plugin validate . && orca plugin install .   # orca-plugin.json의 version을 올려야 다시 설치됨
```

## 라이선스

[MIT](LICENSE)
