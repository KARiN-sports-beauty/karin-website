#!/usr/bin/env python3
"""管理画面の新規予定・編集の予約日時。"""
from __future__ import annotations

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import app as appmod

FAILED = 0
PASSED = 0


def report(ok, name, detail=""):
    global FAILED, PASSED
    if ok:
        PASSED += 1
        print(f"PASS: {name}")
    else:
        FAILED += 1
        print(f"FAIL: {name} {detail}")


def option_is_selected(html, value):
    attrs = re.findall(rf'<option value="{re.escape(value)}"([^>]*)>', html)
    return any("selected" in item for item in attrs)


def main():
    date_s, time_s, combined = appmod.admin_reservation_form_datetime_parts(
        "2026-11-25", "14:00"
    )
    report(
        date_s == "2026-11-25" and time_s == "14:00" and combined == "2026-11-25T14:00",
        "クリックした日時を初期値にする",
        f"{date_s} {time_s} {combined}",
    )

    date_only, time_only, combined_only = appmod.admin_reservation_form_datetime_parts(
        "2026-11-25", ""
    )
    report(
        date_only == "2026-11-25" and time_only == "09:00",
        "日付だけの新規予定は9:00を入れる",
        f"{date_only} {time_only}",
    )

    late_date, late_time, late_combined = appmod.admin_reservation_form_datetime_parts(
        "2026-11-25", "25:00"
    )
    report(
        late_date == "2026-11-25" and late_time == "25:00" and late_combined == "2026-11-25T25:00",
        "24時超のクリック時刻も初期値にする",
        f"{late_date} {late_time} {late_combined}",
    )

    parsed = appmod.parse_admin_reservation_form_datetime("2026-11-25T14:07")
    report(
        parsed is not None and parsed.strftime("%Y-%m-%d %H:%M") == "2026-11-25 14:00",
        "手入力の時刻を15分刻みに丸める",
        str(parsed),
    )

    typed = appmod.parse_admin_reservation_form_datetime("2026-11-26T18:30")
    report(
        typed is not None and typed.strftime("%Y-%m-%d %H:%M") == "2026-11-26 18:30",
        "編集画面で打ち直した日時を保存できる",
        str(typed),
    )

    overnight = appmod.parse_admin_reservation_form_datetime("2026-11-25T25:00")
    report(
        overnight is not None and overnight.strftime("%Y-%m-%d %H:%M") == "2026-11-26 01:00",
        "25:00は翌日1:00として保存する",
        str(overnight),
    )

    report(
        appmod.admin_reservation_default_end_clock("14:00") == "15:00",
        "予定の終了は開始の1時間後を初期値にする",
    )
    report(
        appmod.admin_reservation_default_end_clock("25:30") == "26:00",
        "終了が26:00を超えない",
    )

    new_html = open(os.path.join(ROOT, "templates/admin_reservations_new.html"), encoding="utf-8").read()
    edit_html = open(os.path.join(ROOT, "templates/admin_reservations_edit.html"), encoding="utf-8").read()
    report("initial_date_part" in new_html and "initial_time_part" in new_html, "新規画面は日付と時刻を分けて表示する")
    report("reserved_at_date_part" in edit_html and "reserved_at_time_part" in edit_html, "編集画面は保存済み日時を表示する")
    report('type="hidden" name="reserved_at"' in new_html and 'type="hidden" name="reserved_at"' in edit_html, "送信値はhiddenで日付・時刻入力と同期する")
    report("datetime-local" not in new_html and "datetime-local" not in edit_html, "datetime-local非表示欄に依存しない")
    report('type="date"' in new_html and 'id="reserved_at_date"' in new_html, "新規の開始日はカレンダーで選ぶ")
    report('type="date"' in edit_html and 'id="reserved_at_date"' in edit_html, "編集の開始日はカレンダーで選ぶ")
    report("hour_id = 'reserved_at_hour'" in new_html and "minute_id = 'reserved_at_minute'" in new_html, "新規の開始時刻は時間と分を選ぶ")
    report("hour_id = 'reserved_at_hour'" in edit_html and "minute_id = 'reserved_at_minute'" in edit_html, "編集の開始時刻は時間と分を選ぶ")
    report("hour_id = 'field_end_hour'" in new_html and "minute_id = 'field_end_minute'" in new_html, "新規の終了時刻は時間と分を選ぶ")
    report("hour_id = 'field_end_hour'" in edit_html and "minute_id = 'field_end_minute'" in edit_html, "編集の終了時刻は時間と分を選ぶ")
    report('type="hidden" name="field_end_time"' in new_html and 'type="hidden" name="field_end_time"' in edit_html, "終了時刻は選択結果を送る")
    clock_html = open(os.path.join(ROOT, "templates/_admin_reservation_clock_selects.html"), encoding="utf-8").read()
    report("[0, 15, 30, 45]" in clock_html, "分は15分刻み")
    report("range(27)" in clock_html, "時刻は00時から26時まで選べる")
    report("field_end_time_display" in edit_html, "編集画面は保存済みの終了時刻を表示する")
    report("initial_end_time" in new_html, "新規予定の終了もクリック時刻から初期表示する")

    datetime_idx = new_html.find('id="reservation_datetime_section"')
    patient_idx = new_html.find('id="patient_selection_section"')
    report(
        datetime_idx != -1 and patient_idx != -1 and datetime_idx < patient_idx,
        "新規画面は区分の直後に開始日時を置く",
        f"datetime={datetime_idx} patient={patient_idx}",
    )
    report(
        'id="reserved_at_label"' in new_html
        and "開始日時" in new_html
        and "予約日時" not in new_html.split("updatePlaceTypeFields")[0],
        "新規の開始ラベルは全区分で開始日時",
    )
    report(
        'id="reserved_at_label"' in edit_html and ">開始日時<" in edit_html,
        "編集の開始ラベルは全区分で開始日時",
    )
    report(
        "reservedAtLabel.textContent = '開始日時'" in new_html
        and "reservedAtLabel.textContent = '予約日時'" not in new_html
        and "reservedAtLabel.textContent = '帯同日時'" not in new_html
        and "予定時間（開始）" not in new_html
        and "休憩時間（開始）" not in new_html,
        "区分切替でも開始ラベルを変えない",
    )
    report(
        "reservedAtLabel.textContent = '開始日時'" in edit_html
        and "reservedAtLabel.textContent = '予約日時'" not in edit_html
        and "reservedAtLabel.textContent = '帯同日時'" not in edit_html,
        "編集の区分切替でも開始ラベルを変えない",
    )
    menus_js = open(os.path.join(ROOT, "static/js/admin_reservation_menus.js"), encoding="utf-8").read()
    report(
        "selectReservationFieldOnFocus" in menus_js
        and "dateEl.addEventListener('input'" not in menus_js
        and "timeEl.addEventListener('input'" not in menus_js
        and "hourEl.addEventListener('change'" in menus_js,
        "時刻は選んだときだけ反映する",
    )
    report('maxlength="8"' not in edit_html and 'placeholder="14:00"' not in edit_html, "編集の時刻は手入力欄にしない")
    css = open(os.path.join(ROOT, "static/css/admin_dashboard.css"), encoding="utf-8").read()
    wrap_css = css.split(".admin-reservation-start-pickers .admin-reservation-native-input-wrap", 1)[-1][:500]
    report(
        "flex: 1 1 0" not in wrap_css and "min-height: 44px" in css,
        "狭い画面でも開始・終了欄の高さを0にしない",
        wrap_css[:120],
    )
    report(
        "min-width: 15.5rem" in css
        and "min-width: 6.5rem" in css
        and "grid-template-columns: minmax(0, 1fr) max-content" in css,
        "デスクトップでは時刻の時間と分を細くしない",
    )

    from jinja2 import Environment, FileSystemLoader

    env = Environment(loader=FileSystemLoader(os.path.join(ROOT, "templates")))
    clock = env.get_template("_admin_reservation_clock_selects.html")

    snapped = clock.render(
        hour_id="reserved_at_hour",
        minute_id="reserved_at_minute",
        hour_label="開始時",
        minute_label="開始分",
        selected_hour="14",
        selected_minute="07",
    )
    report(
        option_is_selected(snapped, "14") and option_is_selected(snapped, "00"),
        "7分は00分として選択される",
        snapped[snapped.find("reserved_at_minute"):snapped.find("reserved_at_minute") + 280],
    )

    late = clock.render(
        hour_id="field_end_hour",
        minute_id="field_end_minute",
        hour_label="終了時",
        minute_label="終了分",
        selected_hour="25",
        selected_minute="53",
    )
    report(
        option_is_selected(late, "26") and option_is_selected(late, "00"),
        "25:53は26:00として選択される",
    )

    empty = clock.render(
        hour_id="reserved_at_hour",
        minute_id="reserved_at_minute",
        hour_label="開始時",
        minute_label="開始分",
        selected_hour="",
        selected_minute="",
    )
    report(">時</option>" in empty and ">分</option>" in empty, "未指定の時刻は時と分の選択から始める")

    print(f"\n{PASSED} passed, {FAILED} failed")
    return 1 if FAILED else 0


if __name__ == "__main__":
    raise SystemExit(main())
