# Submission checklist — Long Tail AI Agents (hạn 15/12/2026 23:59 UTC)

- [x] Le nhận CoinGecko Analyst key qua email → điền vào `.env` (không commit) — ĐÃ XONG sáng 11/12: key Analyst (hết hạn 31/12/2026) đã về email 00:32 VN và đã cắm vào `agent/.env` (plan=analyst, file này có trong `.gitignore`, không commit). Lưu ý: lượt chạy thử JUP trong sandbox sáng 11/12 bị chặn egress (CoinGecko pro API + Solana RPC đều 403) nên memo vẫn 0/6 — ĐÂY KHÔNG PHẢI LỖI KEY, cần chạy lại ở môi trường có mạng trước khi tin verdict live.
- [x] Test lại 3 token với Analyst key — ĐÃ XONG 11/12/2026 ~09:40 VN: wSOL GO 95/100 coverage 5/6 (supply RPC trả 0, ghi Data gaps), JUP GO 100/100 coverage 6/6, BONK GO 100/100 coverage 6/6; ticker JUP GO 100/100 coverage 6/6. Memo live đã lưu examples/memo-{wsol,jup,bonk}.md. Đã sửa endpoint top_holders (trước đây /holders 404), parse GT Score/holder distribution, retry lỗi mạng RPC.
- [x] Tạo GitHub repo public, push code — https://github.com/phuoclh123/grounded-token-due-diligence-agent (Le chốt 11/12/2026 push bằng phuoclh123; README có dòng cross-link danh tính lehuuphuoc86; .env bị .gitignore chặn, quét không thấy key thật, .env.example trống; push 8 file 11/12/2026).
- [x] Chụp 3 screenshots và chèn vào README mục Screenshots — ĐÃ XONG 11/12/2026: docs/screenshots/01-memo-go-jup.png (GO 100/100, 6/6), 02-memo-caution-data-gaps.png (CAUTION 60/100, 3/6, chạy không key thật), 03-terminal-run.png; số liệu thật từ memo live, không có API key trong ảnh.
- [x] Video demo 2:32 đã dựng và đăng công khai 11/12/2026 kèm post X: https://x.com/phuoclh133/status/2131237326630379559 (thuyết minh tiếng Anh, token rủi ro CAUTION 45/100 thanh khoản $1.310 thật, JUP GO 100/100 6/6, Data gaps, --watch, identity mở đầu); link đã thay vào submission-draft.md
- [x] Post build-in-public trên X @phuoclh133 tag @coingecko_api + @superteam đã đăng 11/12/2026 kèm video demo: https://x.com/phuoclh133/status/2131237326630379559
- [x] Le nộp trên Superteam Earn bằng tài khoản người: link repo, video, screenshots — ĐÃ XONG 11/12/2026 11:04 VN, "Submission Received" (426 bài lúc nộp)
- [x] Kiểm tra màn hình nộp không đòi submission credit (hackathon track miễn credit) — ĐÃ XONG 11/12/2026: form xác nhận hackathon track miễn credit, không tốn phí

## Đồng bộ danh tính (11/12/2026)
- [x] Identity block duy nhất ở README mục "Author / submission identity" + docs/submission-draft.md: Le Phuoc; Superteam @coffee-inappropriate-79; X @phuoclh133; repo phuoclh123/grounded-token-due-diligence-agent; ghi rõ phuoclh123 + lehuuphuoc86 cùng một người, form CoinGecko khai lehuuphuoc86, repo host phuoclh123.
- [x] Mô tả bài nộp Superteam soạn sẵn dán ngay (docs/submission-draft.md), kèm identity block.
- [x] Post X nguyên văn trong submission-draft.md, Le duyệt đăng 11/12/2026 ("bạn làm luôn cho tôi đi").
- [x] Video mở đầu nêu tên + Superteam + X + repo trên hình và tiếng.

## Kịch bản video demo (≤3 phút)
0:00-0:10 Giới thiệu: "Hi, I'm Le Phuoc — Superteam @coffee-inappropriate-79, X @phuoclh133…" + link repo trên màn hình.
0:00-0:20 Vấn đề: trader bịa số / AI hallucinate số liệu token.
0:20-1:10 Chạy agent với 1 token thật, chỉ vào từng con số kèm nguồn + timestamp.
1:10-1:50 Chạy token rủi ro (thanh khoản mỏng / mint authority còn) → NO-GO kèm lý do.
1:50-2:30 Chỉ phần Data gaps: agent thừa nhận thiếu dữ liệu thay vì bịa.
2:30-3:00 Tổng kết: CoinGecko onchain + Solana RPC cross-check, link repo.

## Upgrade 11 Dec (post-submission, before 15 Dec deadline)
- [x] Megafilter scan `--scan` (Analyst) — live tested, examples/megafilter-scan.md
- [x] Compare mode `--compare` 2-4 tokens — live tested, examples/compare-jup-bonk.md
- [x] Jupiter $100 pre-trade quote in every memo — live tested JUP/BONK/AU79
- [x] Churn warnings (volume/FDV vs thin liquidity) — AU79 CAUTION 60 example
- [x] Demo page docs/index.html pushed (commit 3177180)
- [x] Enable GitHub Pages: repo Settings → Pages → Deploy from branch → main → /docs — ĐÃ XONG 11/12/2026 11:15 VN, demo live: https://phuoclh123.github.io/grounded-token-due-diligence-agent/
- [x] Edit Submission on Superteam: add demo link + new features (browser, Le approved) — ĐÃ XONG 11/12/2026, "Submission updated successfully", không tốn credit
