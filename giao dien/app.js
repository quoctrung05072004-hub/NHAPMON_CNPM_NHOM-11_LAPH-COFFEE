
const SAMPLE_ORDERS = [
  {
    order_id: 201,
    card_number: "B05",
    current_location: "Bàn 3 - Tầng 1",
    created_at: "2026-12-23 09:10:00",
    status: "CHO_PHA",
    items: [
      {
        product_id: 1,
        name: "Cà Phê Muối",
        quantity: 2,
        note: "Ít đường"
      },
      {
        product_id: 32,
        name: "Hồng Trà Đào Thạch Đào",
        quantity: 1,
        note: "Không đá"
      }
    ]
  },
  {
    order_id: 202,
    card_number: "B07",
    current_location: "Chưa cập nhật",
    created_at: "2026-12-23 09:18:00",
    status: "DANG_PHA",
    items: [
      {
        product_id: 10,
        name: "Bạc Xỉu",
        quantity: 1,
        note: "Sữa yến mạch"
      },
      {
        product_id: 24,
        name: "Haru Matcha Latte",
        quantity: 1,
        note: "50% đá"
      }
    ]
  }
];
let allOrders = [];
let isLoadingOrders = false;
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

  const locationEl = document.createElement("div");
  locationEl.className = "order-location";
  locationEl.textContent =
    `Vị trí khách: ${order.current_location || "Chưa cập nhật vị trí"}`;

  const statusLabels = {
    CHO_PHA: "Chờ pha",
    DANG_PHA: "Đang pha",
    DA_PHA: "Đã pha – chờ giao",
    DA_GIAO: "Đã giao",
    DA_HUY: "Đã hủy"
  };

  const statusEl = document.createElement("span");
  statusEl.className = `status-badge status-${order.status || "unknown"}`;
  statusEl.textContent = statusLabels[order.status] || "Chưa rõ trạng thái";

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

    const cleanNote =
      typeof item.note === "string" && item.note.trim() !== ""
        ? item.note.trim()
        : "Không có";

    note.textContent = `Ghi chú riêng: ${cleanNote}`;

    row.appendChild(top);
    row.appendChild(note);
    itemList.appendChild(row);
  });

  const actions = document.createElement("div");
  actions.className = "order-actions";

  const nextActions = {
    CHO_PHA: { label: "Bắt đầu pha", status: "DANG_PHA" },
    DANG_PHA: { label: "Đã pha xong", status: "DA_PHA" },
    DA_PHA: { label: "Đã giao khách", status: "DA_GIAO" }
  };

  const nextAction = nextActions[order.status];

  if (nextAction) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = nextAction.label;
    button.addEventListener("click", () => {
      updateOrderStatus(order.order_id, nextAction.status);
    });
    actions.appendChild(button);
  }

  card.appendChild(header);
  card.appendChild(timeEl);
  card.appendChild(locationEl);
  card.appendChild(statusEl);
  card.appendChild(itemList);

  if (nextAction) {
    card.appendChild(actions);
  }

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

function hienThiDon(orders = allOrders) {
  const container = document.getElementById("don-cho");
  if (!container) return;

  const statusFilter = document.getElementById("status-filter")?.value || "all";
  const direction = document.getElementById("sort-order")?.value || "desc";

  const filtered = statusFilter === "all"
    ? orders
    : orders.filter(order => order.status === statusFilter);

  const sorted = sortOrdersByCreatedAt(filtered, direction);

  if (sorted.length === 0) {
    container.innerHTML = "";
    const empty = document.createElement("div");
    empty.className = "empty-state";
    empty.textContent = "Không có đơn hàng ở trạng thái này.";
    container.appendChild(empty);
    return;
  }

  const elements = sorted.map(createOrderElement);
  container.replaceChildren(...elements);
}

async function updateOrderStatus(orderId, nextStatus) {
  try {
    const response = await fetch(`/api/orders/${orderId}/status`, {
      method: "PATCH",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        status: nextStatus
      })
    });

    if (!response.ok) {
      const errData = await response.json().catch(() => ({}));
      throw new Error(errData.error || `HTTP ${response.status}`);
    }

    await loadOrders();
  } catch (error) {
    alert(`Chưa cập nhật được trạng thái đơn #${orderId}: ${error.message}`);
  }
}

async function loadOrders() {
  if (isLoadingOrders) return;
  isLoadingOrders = true;

  try {
    const response = await fetch("/api/orders", { cache: "no-store" });
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }

    const payload = await response.json();
    const orders = Array.isArray(payload) ? payload : payload?.orders;

    if (!Array.isArray(orders)) {
      throw new Error("JSON đơn hàng không hợp lệ");
    }

    allOrders = orders;
    setSourceBanner(false);
    hienThiDon();
  } catch (error) {
    allOrders = SAMPLE_ORDERS;
    setSourceBanner(true, "chưa có API hoặc đang chạy độc lập");
    hienThiDon();
  } finally {
    isLoadingOrders = false;
  }
}

document.getElementById("status-filter")?.addEventListener("change", () => {
  hienThiDon();
});

document.getElementById("sort-order")?.addEventListener("change", () => {
  hienThiDon();
});

document.getElementById("refresh-btn")?.addEventListener("click", () => {
  loadOrders();
});

loadOrders();

setInterval(() => {
  loadOrders();
}, 10000);