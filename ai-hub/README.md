# AI 통합 허브

질문 하나를 Gemini · Groq · OpenRouter에 동시에 보내고, Gemini가 답변을 하나로 통합하는 설치형 웹앱(PWA)입니다.
빌드나 패키지 설치가 필요 없습니다.

## 실행

- **가장 간단히:** `index.html`을 더블클릭합니다. (앱 설치·오프라인 화면은 제외)
- **앱으로 설치:** 이 폴더에서 `python3 -m http.server 8000` 실행 → 크롬에서 `http://localhost:8000` → 주소창의 설치 버튼
- **휴대폰에 설치:** 이 폴더를 HTTPS 정적 호스팅에 올린 뒤 접속 → 브라우저 메뉴의 "홈 화면에 추가"

## API 키

| AI | 필수 여부 | 발급 | 기본 모델 |
| --- | --- | --- | --- |
| Google Gemini | 필수 | https://aistudio.google.com/apikey | `gemini-3.5-flash-lite` |
| Groq | 선택 | https://console.groq.com/keys | `openai/gpt-oss-120b` |
| OpenRouter | 선택 | https://openrouter.ai/settings/keys | `openrouter/free` |

통합 결론은 답변이 2개 이상일 때 만들어지므로 선택 키를 하나 이상 넣는 것이 좋습니다.
모델이 종료되어 오류가 나면 앱의 **API 키 설정 → 모델 이름**만 바꾸면 됩니다.

키는 각 사용자의 브라우저에 암호화 없이 저장됩니다. 코드에 키를 직접 적어 배포하지 마세요.

## 테스트

```bash
node tests/app.test.js   # Playwright 필요. AI 서버는 가짜 응답으로 대체합니다.
```
