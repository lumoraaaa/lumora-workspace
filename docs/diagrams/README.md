# Sơ đồ Lumora

Bộ tài liệu dùng **một sơ đồ đầy đủ cho mỗi góc nhìn chính**:

| Sơ đồ | Tệp xem | Nguồn có thể sửa |
|---|---|---|
| Kiến trúc toàn hệ thống | [architecture-full.svg](architecture-full.svg) | [render_architecture_full.py](render_architecture_full.py) |
| Use case toàn hệ thống, đúng ba tác nhân | [usecase-full.svg](usecase-full.svg) | [render_usecase_full.py](render_usecase_full.py) |
| Lược đồ lớp toàn hệ thống | [class-full.svg](class-full.svg) | [class-full.puml](class-full.puml) |
| Trạng thái booking bổ trợ | [state-booking.svg](state-booking.svg) | [state-booking.puml](state-booking.puml) |

Sửa nguồn rồi dựng lại SVG:

```bash
python3 docs/diagrams/render_architecture_full.py
python3 docs/diagrams/render_usecase_full.py
java -DPLANTUML_LIMIT_SIZE=8192 -jar plantuml.jar -checkonly docs/diagrams/*.puml
java -DPLANTUML_LIMIT_SIZE=8192 -jar plantuml.jar -tsvg docs/diagrams/*.puml
```

Hai nguồn Python chỉ dùng thư viện chuẩn. PlantUML dùng `!pragma layout smetana`, không cần Graphviz. Khi thay yêu cầu, cập nhật đồng thời [SRS](../SRS-Lumora.md), [báo cáo thiết kế](../bao-cao-thiet-ke-he-thong.md), nguồn sơ đồ và tiêu chí nghiệm thu.
