"""키워드 사전 갱신 스크립트 (GitHub Actions에서 실행).

- 월요일: 지난주 월~일 전체를 정리
- 그 외 요일: 이번 주 월요일~오늘을 "(중간 집계)"로 정리
같은 주차가 이미 있으면 새 결과로 교체한다.
"""
import datetime as dt
import json
import pathlib
import re
import sys

import anthropic

DATA = pathlib.Path(__file__).resolve().parent.parent / "keywords" / "data" / "keywords.json"
KST = dt.timezone(dt.timedelta(hours=9))
CATEGORIES = ["정치", "경제", "금융", "사회", "국제", "밈"]


def week_range(today: dt.date):
    if today.weekday() == 0:
        start = today - dt.timedelta(days=7)
        return start, start + dt.timedelta(days=6), False
    start = today - dt.timedelta(days=today.weekday())
    return start, today, True


def week_label(start: dt.date) -> str:
    thu = start + dt.timedelta(days=3)
    return f"{thu.year}년 {thu.month}월 {(thu.day - 1) // 7 + 1}주차"


def extract_json(text: str):
    m = re.search(r"```json\s*(.*?)```", text, re.S)
    raw = m.group(1) if m else text[text.find("[") : text.rfind("]") + 1]
    return json.loads(raw)


def validate(items):
    if not isinstance(items, list) or not 5 <= len(items) <= 15:
        raise ValueError(f"키워드 개수가 이상함: {len(items) if isinstance(items, list) else type(items)}")
    for k in items:
        for f in ("title", "category", "meaning", "why", "background", "sources"):
            if not k.get(f):
                raise ValueError(f"'{k.get('title')}'에 {f} 없음")
        if k["category"] not in CATEGORIES:
            raise ValueError(f"'{k['title']}' 분야 이상: {k['category']}")
        k.setdefault("related", [])
    return items


def main():
    today = dt.datetime.now(KST).date()
    start, end, partial = week_range(today)
    iso = start.isocalendar()
    week_id = f"{iso[0]}-W{iso[1]:02d}"
    label = week_label(start) + (" (중간 집계)" if partial else "")

    data = json.loads(DATA.read_text(encoding="utf-8"))
    recent = [k["title"] for w in data["weeks"] if w["id"] != week_id for k in w["keywords"]][:30]

    prompt = f"""한국 기준으로 {start.isoformat()}부터 {end.isoformat()}까지 화제가 된 금융/경제/정치/사회/국제 키워드와 밈을 10~12개 골라 "키워드 사전" 카드로 정리해 주세요. 밈은 2~3개 포함합니다.

읽는 사람은 경제·시사 초보입니다. 과장 없이 담백하게, 한국어로 씁니다.
웹 검색으로 그 기간 기사를 찾아 사실을 확인하세요. 숫자·날짜·인물은 출처에 있는 것만 쓰고, 확정되지 않은 것은 그렇다고 씁니다. 기간 밖의 일은 넣지 않습니다.
최근 주차에 이미 다룬 키워드: {", ".join(recent) or "없음"}. 이들은 새 진전이 있을 때만 다시 넣습니다.

마지막에 아래 형식의 JSON 배열 하나만 ```json 코드블록으로 출력하세요.
[{{"title": "키워드", "category": "{'/'.join(CATEGORIES)} 중 하나",
  "meaning": "뜻 (1~2문장)", "why": "왜 지금 화제인지 (날짜·숫자 포함)", "background": "배경 (2~4문장)",
  "origin": "밈만: 유래", "usage": "밈만: 쓰임새 예시",
  "related": [{{"term": "관련 용어", "desc": "한 줄 설명"}}],
  "sources": [{{"name": "매체명 기사 제목", "url": "https://..."}}]}}]"""

    client = anthropic.Anthropic()
    messages = [{"role": "user", "content": prompt}]
    for _ in range(5):
        with client.beta.messages.stream(
            model="claude-opus-5-5",
            max_tokens=32000,
            thinking={"type": "adaptive"},
            output_config={"effort": "medium"},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            tools=[{"type": "web_search_20260318", "name": "web_search", "max_uses": 12,
                    "user_location": {"type": "approximate", "country": "KR", "timezone": "Asia/Seoul"}}],
            messages=messages,
        ) as stream:
            resp = stream.get_final_message()
        if resp.stop_reason == "pause_turn":
            messages.append({"role": "assistant", "content": resp.content})
            continue
        break
    if resp.stop_reason == "refusal":
        sys.exit("모델이 요청을 거절함")
    text = "".join(b.text for b in resp.content if b.type == "text")
    items = validate(extract_json(text))
    print(f"사용 토큰: 입력 {resp.usage.input_tokens}, 출력 {resp.usage.output_tokens}")

    week = {"id": week_id, "label": label, "start": start.isoformat(), "end": end.isoformat(),
            "published": today.isoformat(), "keywords": items}
    data["weeks"] = [week] + [w for w in data["weeks"] if w["id"] != week_id]
    data["weeks"].sort(key=lambda w: w["start"], reverse=True)
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{label} ({start}~{end}): " + ", ".join(k["title"] for k in items))


if __name__ == "__main__":
    main()
