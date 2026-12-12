# Blender Character Studio — Meshy + Blender 4.5

Thư viện nhân vật 3D tạo bằng **Meshy MCP** kết hợp hậu kỳ & kiểm định trong **Blender 4.5 LTS**, xem trực tiếp 360° và chạy animation trên trình duyệt qua **Character Studio**.

## Cấu trúc dự án

```text
art/work/meshy-characters/           # Toàn bộ nhân vật Meshy, ảnh cắt 4 góc, bản Blender hậu kỳ & báo cáo QA
  inputs/                            # 4 góc trực giao sạch cắt từ bảng tham chiếu (Nam & Nữ)
  male/                              # Nam 1,75 m (raw, rigged Mixamo GLB/FBX, Walking/Running, QA)
  female/                            # Nữ 1,70 m (raw, bản Blender đã mở lòng váy + lót + chân + giày)
docs/
  Blender_Master_Character_V3_Complete/  # 6 bảng tham chiếu thiết kế gốc (giữ nguyên)
  3d/                                # Quy chuẩn 3D và quy trình kiểm thử 5 skill
  code-quality.md                    # Quy chuẩn mã nguồn
scripts/                             # Dev server, lập chỉ mục GLB, kiểm định glTF & skill
tests/                               # Kiểm thử bộ lọc và mã hóa UTF-8 tiếng Việt
.agents/skills/                      # 4 skill bắt buộc (character-artist, cloth-sim, hair-groom, rigging)
```

## Xem nhân vật trực tiếp

```sh
npm install
npm run dev
```

Mở http://127.0.0.1:4173 trong trình duyệt. Hỗ trợ xoay 360° (**Trước / Bên phải / Sau / Bên trái**, **Xoay 360°**), chuyển đổi phiên bản (`T-pose · Rig` / `Đi bộ` / `Chạy bộ`), phát/tạm dừng animation, đổi nền sáng/tối và tải GLB.

## Kiểm định dự án

```sh
npm run check:skills   # Kiểm tra 4 skill bắt buộc & tài liệu quy trình
npm run catalog        # Lập chỉ mục và kiểm tra header GLB -> source-catalog.json
npm run test:viewer    # Kiểm thử bộ lọc & UTF-8 tiếng Việt
npm run check          # Kiểm định Khronos glTF Validator cho các GLB Meshy
```

Khi tạo hoặc chỉnh sửa nhân vật phải tuân thủ [AGENTS.md](AGENTS.md), [quy trình 5 skill & kiểm thử](docs/3d/character-workflow.md), [tài liệu pipeline Meshy](art/work/meshy-characters/README.md) và ghi lại thay đổi tại [CHANGELOG.md](CHANGELOG.md).
