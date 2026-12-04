const SAMPLE_ORDERS = [
  {
    order_id: 201,
    card_number: "15",
    created_at: "2026-12-02 09:10:00",
    items: [
      { name: "Trà đào cam sả", quantity: 1, note: "Ít đường, nhiều đá" },
      { name: "Cà phê sữa đá", quantity: 2, note: "Không đá" },
      { name: "Trà vải hoa hồng", quantity: 1, note: "" }
    ]
  },
  {
    order_id: 202,
    card_number: "07",
    created_at: "2026-12-02 09:18:00",
    items: [
      { name: "Bạc xỉu", quantity: 1, note: "Ít ngọt" },
      { name: "Matcha latte", quantity: 1, note: "50% đá" }
    ]
  },
  {
    order_id: 203,
    card_number: "22",
    created_at: "2026-12-02 09:25:00",
    items: [
      { name: "Cà phê đen đá", quantity: 1, note: "" }
    ]
  }
];

function parseTimestamp(dateStr) {
  if (!dateStr) return 0;
  const normalized = String(dateStr).replace(" ", "T");
  const parsed = Date.parse(normalized);
  return Number.isNaN(parsed) ? 0 : parsed;
}

function sortOrdersByCreatedAt(orders, direction = "desc") {
  return [...orders].sort((a, b) => {
    const tA = parseTimestamp(a.created_at);
    const tB = parseTimestamp(b.created_at);
    return direction === "asc" ? tA - tB : tB - tA;
  });
}

function createOrderElement(order) {
  const card = document.createElement("article");
  card.className = "order-card";

  const header = document.createElement("div");
  header.className = "order-header";

  const title = document.createElement("h2");
  title.className = "order-title";
  title.textContent = `Đơn #${order.order_id ?? ""}`;

  const cardBadge = document.createElement("span");
  cardBadge.className = "card-badge";
  cardBadge.textContent = `Thẻ số ${order.card_number ?? "—"}`;

  header.appendChild(title);
  header.appendChild(cardBadge);

  const timeEl = document.createElement("div");
  timeEl.className = "order-time";
  timeEl.textContent = `Thời gian tạo: ${order.created_at || "Chưa rõ"}`;

  const itemList = document.createElement("div");
  itemList.className = "item-list";

  const items = Array.isArray(order.items) ? order.items : [];
  items.forEach((item) => {
    const row = document.createElement("div");
    row.className = "item-row";

    const top = document.createElement("div");
    top.className = "item-top";

    const itemName = document.createElement("span");
    itemName.textContent = item.name ?? "Món chưa rõ tên";

    const itemQty = document.createElement("span");
    itemQty.textContent = `SL: ${item.quantity ?? 0}`;

    top.appendChild(itemName);
    top.appendChild(itemQty);

    const note = document.createElement("div");
    note.className = "item-note";
    const cleanNote = typeof item.note === "string" && item.note.trim() !== ""
      ? item.note.trim()
      : "Không có";
    note.textContent = `Ghi chú riêng: ${cleanNote}`;

    row.appendChild(top);
    row.appendChild(note);
    itemList.appendChild(row);
  });

  card.appendChild(header);
  card.appendChild(timeEl);
  card.appendChild(itemList);

  return card;
}

function setSourceBanner(isSample, reason = "") {
  const banner = document.getElementById("data-source-banner");
  if (!banner) return;

  if (isSample) {
    banner.classList.remove("live");
    banner.textContent = reason
      ? `Đang dùng dữ liệu mẫu (${reason})`
      : "Đang dùng dữ liệu mẫu (chưa kết nối API GET /api/orders)";
  } else {
    banner.classList.add("live");
    banner.textContent = "Đang hiển thị dữ liệu từ API GET /api/orders";
  }
}

function hienThiDon(orders) {
  const container = document.getElementById("don-cho");
  if (!container) return;

  const direction = document.getElementById("sort-order")?.value || "desc";
  const sorted = sortOrdersByCreatedAt(orders, direction);

  if (sorted.length === 0) {
    container.innerHTML = "";
    const empty = document.createElement("div");
    empty.className = "empty-state";
    empty.textContent = "Hiện chưa có đơn nào trong danh sách.";
    container.appendChild(empty);
    return;
  }

  const elements = sorted.map(createOrderElement);
  container.replaceChildren(...elements);
}

async function loadOrders() {
  try {
    const response = await fetch("/api/orders", { cache: "no-store" });
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    const payload = await response.json();
    const orders = Array.isArray(payload) ? payload : payload.orders;
    if (!Array.isArray(orders)) {
      throw new Error("Cấu trúc JSON không phải mảng đơn hàng");
    }
    setSourceBanner(false);
    hienThiDon(orders);
  } catch (error) {
    setSourceBanner(true, "chưa có API hoặc đang chạy độc lập");
    hienThiDon(SAMPLE_ORDERS);
  }
}

document.getElementById("sort-order")?.addEventListener("change", () => {
  loadOrders();
});

document.getElementById("refresh-btn")?.addEventListener("click", () => {
  loadOrders();
});

loadOrders();