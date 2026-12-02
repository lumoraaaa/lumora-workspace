<p align="center">
  <img src="./assets/lumora-mark.svg" alt="Logo Lumora Photo Studio" width="180" />
</p>

<p align="center">
  <img src="./assets/lumora-banner.svg" alt="Lumora — Nền tảng đặt lịch và quản lý dịch vụ chụp ảnh trực tuyến tích hợp trí tuệ nhân tạo" width="100%" />
</p>

<p align="center">
  <strong>Lumora — Nền tảng đặt lịch và quản lý dịch vụ chụp ảnh trực tuyến tích hợp trí tuệ nhân tạo</strong><br/>
  Đồ án ngành Công nghệ phần mềm · Trường Đại học Giao thông vận tải TP. Hồ Chí Minh (UTH)
</p>

<p align="center">
  <a href="https://lumora.kdigital.vn/">Trải nghiệm website</a> ·
  <a href="https://github.com/lumoraaaa/lumora-workspace">Mã nguồn & hướng dẫn chạy</a> ·
  <a href="https://github.com/lumoraaaa/lumora-workspace/blob/main/docs/README.md">Tài liệu kỹ thuật</a>
</p>

<p align="center">
  <img src="./assets/tech/nextdotjs.svg" alt="Next.js" title="Next.js" width="52" height="52" />
  <img src="./assets/tech/react.svg" alt="React" title="React" width="52" height="52" />
  <img src="./assets/tech/typescript.svg" alt="TypeScript" title="TypeScript" width="52" height="52" />
  <img src="./assets/tech/nestjs.svg" alt="NestJS" title="NestJS" width="52" height="52" />
  <img src="./assets/tech/prisma.svg" alt="Prisma" title="Prisma" width="52" height="52" />
  <img src="./assets/tech/postgresql.svg" alt="PostgreSQL" title="PostgreSQL" width="52" height="52" />
  <img src="./assets/tech/redis.svg" alt="Redis" title="Redis" width="52" height="52" />
  <img src="./assets/tech/docker.svg" alt="Docker" title="Docker" width="52" height="52" />
</p>

## Sản phẩm

Lumora kết nối khách hàng với studio chụp ảnh qua một luồng đặt lịch trực tuyến. Khách xem gói chụp, chọn khung giờ, thanh toán và theo dõi album sau buổi chụp. Nhiếp ảnh gia có không gian làm việc riêng; quản trị viên quản lý lịch, dịch vụ, nội dung website và hoạt động studio.

| Khu vực | Chức năng đã triển khai |
| --- | --- |
| Website công khai | Gói chụp, portfolio, bài viết, trang chủ quản lý bằng Website Builder |
| Khách hàng | Đặt lịch, chọn trả ngay hoặc sau buổi chụp, theo dõi đơn, album ảnh, đánh giá và hỗ trợ |
| Nhiếp ảnh gia | Lịch làm việc, công việc, media, portfolio và hồ sơ |
| Quản trị viên | Dịch vụ, booking, thanh toán, nhân sự, khách hàng, media, Website Builder và AI |
| Trợ lý AI | Tư vấn gói, lịch trống, chi phí và chính sách bằng dữ liệu hệ thống; không tự tạo hoặc thay đổi booking |

## Giao diện thực tế

Các ảnh dưới đây chụp từ ứng dụng Lumora đang chạy local với dữ liệu demo; giao diện có thể khác bản triển khai tại thời điểm xem.

| Trang chủ | Danh sách gói chụp |
| --- | --- |
| <img src="./assets/home.webp" alt="Trang chủ Lumora" width="100%" /> | <img src="./assets/services.webp" alt="Danh sách gói chụp Lumora" width="100%" /> |
| Portfolio | Đặt lịch |
| <img src="./assets/portfolio.webp" alt="Portfolio Lumora" width="100%" /> | <img src="./assets/booking.webp" alt="Giao diện đặt lịch Lumora" width="100%" /> |
| Trợ lý AI | Website Builder |
| <img src="./assets/ai-assistant.webp" alt="Trợ lý AI Lumora trên trang chủ" width="100%" /> | <img src="./assets/website-builder.webp" alt="Trình chỉnh sửa Website Builder của quản trị viên" width="100%" /> |

## Kiến trúc

```mermaid
flowchart LR
    U[Trình duyệt] --> FE[Next.js App Router]
    FE --> API[NestJS API]
    API --> DB[(PostgreSQL + pgvector)]
    API --> REDIS[(Redis)]
    API --> S3[Object storage S3 / R2]
    API --> PAY[SePay]
    API --> MAIL[SMTP]
    API --> LLM[Anthropic / OpenAI]
```

| Tầng | Công nghệ |
| --- | --- |
| Frontend | Next.js 16, React 19, TypeScript, Tailwind CSS |
| Backend | NestJS 12, Prisma 7, Swagger, Vitest |
| Dữ liệu | PostgreSQL 17, pgvector, Redis |
| Tích hợp | S3/R2 cho media, SePay cho thanh toán, SMTP cho email |
| Triển khai | Docker Compose, Dokploy |

### Trợ lý AI và RAG

Trợ lý sử dụng provider Anthropic hoặc OpenAI theo cấu hình. Kiến thức studio được chuẩn hóa, chia đoạn và embedding vào PostgreSQL/pgvector; truy xuất kết hợp vector và từ khóa, sau đó trả lời kèm nguồn. Giá, gói chụp và lịch trống được đọc qua các tool nghiệp vụ tại thời điểm hỏi. Backend giới hạn lượt, chi phí, kiểm tra trích dẫn và không cho trợ lý thực hiện thao tác đặt lịch.

```mermaid
flowchart LR
    Q[Câu hỏi khách hàng] --> O[AI orchestrator]
    O --> R[Tra cứu tri thức: vector + từ khóa]
    O --> T[Tool: gói, giá, lịch, studio]
    R --> P[LLM + kiểm tra nguồn]
    T --> P
    P --> A[Câu trả lời và thẻ dữ liệu]
```

Chi tiết: [trợ lý AI](https://github.com/lumoraaaa/lumora-workspace/blob/main/docs/ai-assistant-module.md) · [RAG và kho tri thức](https://github.com/lumoraaaa/lumora-workspace/blob/main/docs/ai-knowledge-base.md).

## Repository

| Repository | Vai trò |
| --- | --- |
| [lumora-workspace](https://github.com/lumoraaaa/lumora-workspace) | Workspace, Docker Compose, tài liệu, sơ đồ và hai Git submodule |
| [lumora-fe](https://github.com/lumoraaaa/lumora-fe) | Ứng dụng Next.js cho website công khai, khách hàng, nhiếp ảnh gia, quản trị viên |
| [lumora-be](https://github.com/lumoraaaa/lumora-be) | API NestJS, Prisma schema/migrations, nghiệp vụ và AI |
| [.github](https://github.com/lumoraaaa/.github) | Trang giới thiệu GitHub Organization |

## Tài liệu và nhóm phát triển

[SRS](https://github.com/lumoraaaa/lumora-workspace/blob/main/docs/SRS-Lumora.md) · [Kiến trúc & UML](https://github.com/lumoraaaa/lumora-workspace/tree/main/docs/diagrams) · [API/Swagger](https://github.com/lumoraaaa/lumora-be#t%C3%A0i-li%E1%BB%87u) · [Triển khai](https://github.com/lumoraaaa/lumora-workspace/blob/main/docs/deploy-dokploy.md) · [Chỉ mục tài liệu](https://github.com/lumoraaaa/lumora-workspace/blob/main/docs/README.md)

**Nhóm 7 · Mã học phần 012012213905**

| MSSV | Thành viên |
| --- | --- |
| 086206006318 | Ngô Quốc Kha |
| 082206001645 | Nguyễn Quang Huy |
