// Dữ liệu menu mẫu dùng khi GET /api/products chưa sẵn sàng hoặc đang test độc lập
const SAMPLE_PRODUCTS = [
  { product_id: 1, name: "Cà Phê Muối", price: 28000, available: true, category: "Phin Coffee" },
  { product_id: 2, name: "Phin Đen/Sữa", price: 25000, available: true, category: "Phin Coffee" },
  { product_id: 3, name: "Cà Phê Dừa", price: 39000, available: true, category: "Phin Coffee" },
  { product_id: 4, name: "Latte Quế S'more", price: 55000, available: true, category: "Hot Beverages" },
  { product_id: 5, name: "Sô-cô-la Kem Muối", price: 45000, available: true, category: "Hot Beverages" },
  { product_id: 6, name: "Trà Gừng Cam Quế Mật Ong", price: 35000, available: true, category: "Hot Beverages" },
  { product_id: 7, name: "Espresso Đen/Sữa", price: 20000, available: true, category: "Espresso" },
  { product_id: 8, name: "Cà Phê Đen/Sữa SG", price: 28000, available: true, category: "Espresso" },
  { product_id: 9, name: "Americano", price: 28000, available: true, category: "Espresso" },
  { product_id: 10, name: "Bạc Xỉu", price: 35000, available: true, category: "Espresso" },
  { product_id: 11, name: "Latte/Cappuccino", price: 39000, available: true, category: "Espresso" },
  { product_id: 12, name: "Cà Phê Kem Trứng", price: 39000, available: true, category: "Espresso" },
  { product_id: 13, name: "Latte Kem Cheese", price: 45000, available: true, category: "Espresso" },
  { product_id: 14, name: "Cà Phê Trứng Croissant", price: 45000, available: true, category: "Espresso" },
  { product_id: 15, name: "Tắc Muối Thạch Chanh Aiyu", price: 35000, available: true, category: "Juice" },
  { product_id: 16, name: "Ổi Hồng Muối Ô Mai", price: 35000, available: true, category: "Juice" },
  { product_id: 17, name: "Cam", price: 35000, available: true, category: "Juice" },
  { product_id: 18, name: "Dừa Vải", price: 35000, available: true, category: "Juice" },
  { product_id: 19, name: "Chanh Xí Muội", price: 30000, available: true, category: "Juice" },
  { product_id: 20, name: "Cold Brew Mãng Cầu", price: 45000, available: true, category: "Cold Brew" },
  { product_id: 21, name: "Cold Brew Dứa", price: 45000, available: false, category: "Cold Brew" },
  { product_id: 22, name: "Cold Brew Bưởi", price: 39000, available: true, category: "Cold Brew" },
  { product_id: 23, name: "Cold Brew Cam Vàng", price: 39000, available: true, category: "Cold Brew" },
  { product_id: 24, name: "Haru Matcha Latte", price: 55000, available: true, category: "Matcha" },
  { product_id: 25, name: "Aki Matcha Latte", price: 45000, available: true, category: "Matcha" },
  { product_id: 26, name: "Matcha Dừa", price: 45000, available: true, category: "Matcha" },
  { product_id: 27, name: "Matcha Dâu Tây", price: 45000, available: true, category: "Matcha" },
  { product_id: 28, name: "Matcha Xoài", price: 45000, available: true, category: "Matcha" },
  { product_id: 29, name: "Trà Me Dứa Hạt Đác", price: 45000, available: true, category: "Tea / Milk Tea" },
  { product_id: 30, name: "Trà Mãng Cầu Pha Lê", price: 45000, available: true, category: "Tea / Milk Tea" },
  { product_id: 31, name: "Lục Trà Lài Vải Hoa Hồng", price: 45000, available: true, category: "Tea / Milk Tea" },
  { product_id: 32, name: "Hồng Trà Đào Thạch Đào", price: 45000, available: true, category: "Tea / Milk Tea" },
  { product_id: 33, name: "Trà Sữa Bơ Gạo Rang", price: 39000, available: true, category: "Tea / Milk Tea" },
  { product_id: 34, name: "Lục Trà Sữa Hồng Đào", price: 39000, available: true, category: "Tea / Milk Tea" },
  { product_id: 35, name: "Xoài", price: 45000, available: true, category: "Smoothies" },
  { product_id: 36, name: "Dâu tây", price: 45000, available: true, category: "Smoothies" },
  { product_id: 37, name: "Bơ Già Dừa Non", price: 45000, available: true, category: "Creative Mix" },
  { product_id: 38, name: "Cacao Cốt Dừa", price: 39000, available: false, category: "Creative Mix" },
];
let products = [...SAMPLE_PRODUCTS];
let cart = []; // Mỗi phần tử: { product_id, name, price, stock, quantity, note }

const elMenuList = document.getElementById("menu-list");
const elSearchInput = document.getElementById("search-input");
const elBtnReloadMenu = document.getElementById("btn-reload-menu");
const elMenuSourceBadge = document.getElementById("menu-source-badge");

const elCardNumber = document.getElementById("card-number");
const elPaymentMethod = document.getElementById("payment-method");
const elCartList = document.getElementById("cart-list");
const elTotalAmount = document.getElementById("total-amount");
const elErrorBox = document.getElementById("error-box");
const elSuccessBox = document.getElementById("success-box");
const elBtnCreateOrder = document.getElementById("btn-create-order");
const elBtnClearCart = document.getElementById("btn-clear-cart");

function formatVND(amount) {
  return Number(amount || 0).toLocaleString("vi-VN") + "đ";
}

function showError(message) {
  elSuccessBox.hidden = true;
  elSuccessBox.textContent = "";
  elErrorBox.hidden = false;
  elErrorBox.textContent = message;
}

function showSuccess(message) {
  elErrorBox.hidden = true;
  elErrorBox.textContent = "";
  elSuccessBox.hidden = false;
  elSuccessBox.textContent = message;
}

function clearMessages() {
  elErrorBox.hidden = true;
  elErrorBox.textContent = "";
  elSuccessBox.hidden = true;
  elSuccessBox.textContent = "";
}

function isProductAvailable(product) {
  const stock = typeof product.stock === "number" ? product.stock : null;
  if (product.available === false) return false;
  if (stock !== null && stock <= 0) return false;
  return true;
}

// Chuẩn hóa dữ liệu món để thống nhất giá và trạng thái từ mọi nguồn
function normalizeProducts(rawList) {
  if (!Array.isArray(rawList)) return [...SAMPLE_PRODUCTS];
  return rawList.map((item, idx) => {
    const id = item.id ?? item.product_id ?? idx + 1;
    const rawPrice = Number(item.price ?? item.unit_price ?? 0);
    const price = Number.isNaN(rawPrice) || rawPrice < 0 ? 0 : rawPrice;
    const stock =
      item.stock !== undefined && item.stock !== null ? Number(item.stock) : null;
    const available =
      item.available !== undefined
        ? Boolean(item.available)
        : stock !== null
          ? stock > 0
          : true;

    return {
      id,
      name: String(item.name ?? item.product_name ?? `Món #${id}`),
      price,
      stock,
      available,
      category: String(item.category ?? "")
    };
  });
}

// Đọc GET /api/products khi có sẵn; nếu lỗi/chưa chạy thì dùng SAMPLE_PRODUCTS
async function loadMenu() {
  clearMessages();
  try {
    const response = await fetch("/api/products", { method: "GET" });
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    const data = await response.json();
    const list = Array.isArray(data) ? data : data.products || data.items || [];
    if (!Array.isArray(list) || list.length === 0) {
      throw new Error("Danh sách món trống");
    }
    products = normalizeProducts(list);
    elMenuSourceBadge.textContent = "Nguồn menu: GET /api/products";
  } catch (_err) {
    products = normalizeProducts(SAMPLE_PRODUCTS);
    elMenuSourceBadge.textContent = "Nguồn menu: Dữ liệu mẫu (chưa kết nối API)";
  }
  renderMenu();
}

function renderMenu() {
  const keyword = (elSearchInput.value || "").trim().toLowerCase();
  const category = document.getElementById("category-filter").value;
  const filtered = products.filter(
    (p) =>
      p.name.toLowerCase().includes(keyword) &&
      (category === "" || p.category === category)
  );
  elMenuList.innerHTML = "";

  if (filtered.length === 0) {
    elMenuList.innerHTML = `<p class="empty-text">Không tìm thấy món phù hợp.</p>`;
    return;
  }

  filtered.forEach((product) => {
    const available = isProductAvailable(product);
    const card = document.createElement("div");
    card.className = `menu-card ${available ? "" : "out-of-stock"}`.trim();

    const stockInfo =
      product.stock !== null && product.stock !== undefined
        ? `Còn: ${product.stock}`
        : available
          ? "Còn hàng"
          : "Hết hàng";

    card.innerHTML = `
      <div>
        <div class="menu-name">${escapeHtml(product.name)}</div>
        <div class="menu-meta">ID: ${product.id} • ${escapeHtml(stockInfo)}</div>
      </div>
      <div>
        <div class="menu-price">${formatVND(product.price)}</div>
        ${!available ? `<div class="menu-status-out">Hết hàng</div>` : ""}
      </div>
    `;

    const btnAdd = document.createElement("button");
    btnAdd.type = "button";
    btnAdd.className = "btn-add";
    btnAdd.textContent = available ? "+ Thêm món" : "Hết hàng";
    btnAdd.disabled = !available;
    btnAdd.addEventListener("click", () => addToCart(product.id));

    card.appendChild(btnAdd);
    elMenuList.appendChild(card);
  });
}

function addToCart(productId) {
  clearMessages();
  const product = products.find((p) => p.id === productId);
  if (!product) {
    showError("Không tìm thấy thông tin món.");
    return;
  }

  if (!isProductAvailable(product)) {
    showError(`Món "${product.name}" hiện đã hết hàng, không thể thêm vào đơn.`);
    return;
  }

  const existing = cart.find((item) => item.product_id === product.id);
  if (existing) {
    const nextQty = existing.quantity + 1;
    if (product.stock !== null && nextQty > product.stock) {
      showError(
        `Món "${product.name}" chỉ còn tối đa ${product.stock} phần.`
      );
      return;
    }
    existing.quantity = nextQty;
    existing.price = product.price;
  } else {
    cart.push({
      product_id: product.id,
      name: product.name,
      price: product.price,
      stock: product.stock,
      quantity: 1,
      note: ""
    });
  }

  renderCart();
}

function updateQuantity(productId, rawValue) {
  clearMessages();
  const item = cart.find((x) => x.product_id === productId);
  if (!item) return;

  const parsed = Number(rawValue);
  if (!Number.isInteger(parsed) || parsed <= 0) {
    showError(
      `Số lượng của món "${item.name}" phải là số nguyên lớn hơn 0 (không nhận 0 hoặc số âm).`
    );
    renderCart();
    return;
  }

  if (item.stock !== null && parsed > item.stock) {
    showError(
      `Số lượng của món "${item.name}" (${parsed}) vượt quá số lượng còn lại (${item.stock}).`
    );
    renderCart();
    return;
  }

  const latestProduct = products.find((p) => p.id === productId);
  if (latestProduct) {
    item.price = latestProduct.price;
  }

  item.quantity = parsed;

  // Cập nhật ngay thành tiền của dòng này
  const lineTotal = (Number(item.price) || 0) * item.quantity;
  const lineTotalEl = document.querySelector(
    `[data-line-total-id="${productId}"]`
  );
  if (lineTotalEl) {
    lineTotalEl.textContent = formatVND(lineTotal);
  }

  // Cập nhật ngay tổng tiền toàn đơn
  updateTotal();
}

function updateNote(productId, noteText) {
  const item = cart.find((x) => x.product_id === productId);
  if (!item) return;
  item.note = noteText;
}

function removeFromCart(productId) {
  clearMessages();
  cart = cart.filter((x) => x.product_id !== productId);
  renderCart();
}

function calculateTotal() {
  return cart.reduce((sum, item) => {
    const qty = Number(item.quantity) || 0;
    const latestProduct = products.find((p) => p.id === item.product_id);
    const price = latestProduct
      ? Number(latestProduct.price) || 0
      : Number(item.price) || 0;
    return sum + qty * price;
  }, 0);
}

function updateTotal() {
  elTotalAmount.textContent = formatVND(calculateTotal());
}

function renderCart() {
  elCartList.innerHTML = "";

  if (cart.length === 0) {
    elCartList.innerHTML = `<p class="empty-text">Chưa có món nào trong đơn.</p>`;
    updateTotal();
    return;
  }

  cart.forEach((item) => {
    const latestProduct = products.find((p) => p.id === item.product_id);
    const unitPrice = latestProduct
      ? Number(latestProduct.price) || 0
      : Number(item.price) || 0;
    item.price = unitPrice;

    const row = document.createElement("div");
    row.className = "cart-item";

    const lineTotal = unitPrice * (Number(item.quantity) || 0);

    const topDiv = document.createElement("div");
    topDiv.className = "cart-item-header";
    topDiv.innerHTML = `
      <div>
        <div class="cart-item-title">${escapeHtml(item.name)}</div>
        <div class="cart-item-sub">Đơn giá: ${formatVND(unitPrice)} • ID: ${item.product_id}</div>
      </div>
    `;

    const btnRemove = document.createElement("button");
    btnRemove.type = "button";
    btnRemove.className = "btn-remove";
    btnRemove.textContent = "Xóa";
    btnRemove.addEventListener("click", () => removeFromCart(item.product_id));
    topDiv.appendChild(btnRemove);

    const controlsDiv = document.createElement("div");
    controlsDiv.className = "cart-item-controls";

    const qtyWrap = document.createElement("div");
    qtyWrap.className = "qty-group";
    const qtyLabel = document.createElement("label");
    qtyLabel.textContent = "SL:";

    const qtyInput = document.createElement("input");
    qtyInput.type = "number";
    qtyInput.min = "1";
    qtyInput.step = "1";
    qtyInput.className = "cart-qty-input";
    qtyInput.value = String(item.quantity);
    qtyInput.setAttribute("aria-label", `Số lượng cho ${item.name}`);

    qtyInput.addEventListener("input", (e) => {
      if (e.target.value === "") return;
      updateQuantity(item.product_id, e.target.value);
    });
    qtyInput.addEventListener("change", (e) =>
      updateQuantity(item.product_id, e.target.value)
    );

    qtyWrap.appendChild(qtyLabel);
    qtyWrap.appendChild(qtyInput);

    const lineTotalEl = document.createElement("span");
    lineTotalEl.className = "cart-line-total";
    lineTotalEl.setAttribute("data-line-total-id", String(item.product_id));
    lineTotalEl.textContent = formatVND(lineTotal);

    controlsDiv.appendChild(qtyWrap);
    controlsDiv.appendChild(lineTotalEl);

    // Ô ghi chú độc lập cho từng dòng món
    const noteInput = document.createElement("input");
    noteInput.type = "text";
    noteInput.className = "cart-note-input";
    noteInput.placeholder = `Ghi chú riêng cho "${item.name}" (vd: Ít đường, Không đá)...`;
    noteInput.value = item.note || "";
    noteInput.setAttribute("aria-label", `Ghi chú cho ${item.name}`);
    noteInput.addEventListener("input", (e) =>
      updateNote(item.product_id, e.target.value)
    );

    row.appendChild(topDiv);
    row.appendChild(controlsDiv);
    row.appendChild(noteInput);
    elCartList.appendChild(row);
  });

  updateTotal();
}

function validateOrderBeforeSend(cardNumber) {
  if (!cardNumber) {
    return "Vui lòng nhập số thẻ (card_number) trước khi tạo đơn.";
  }
  if (cart.length === 0) {
    return "Đơn hàng chưa có món nào. Vui lòng chọn ít nhất 1 món.";
  }

  for (const item of cart) {
    const qty = Number(item.quantity);
    if (!Number.isInteger(qty) || qty <= 0) {
      return `Số lượng món "${item.name}" không hợp lệ (phải lớn hơn 0).`;
    }
    const latestProduct = products.find((p) => p.id === item.product_id);
    if (latestProduct && !isProductAvailable(latestProduct)) {
      return `Món "${item.name}" hiện đã hết hàng.`;
    }
    if (
      latestProduct &&
      latestProduct.stock !== null &&
      qty > latestProduct.stock
    ) {
      return `Món "${item.name}" chỉ còn ${latestProduct.stock} phần.`;
    }
  }

  return null;
}

async function taoDon(soThe, gioHang) {
  const payload = {
    card_number: soThe.trim().toUpperCase(),
    payment_method: elPaymentMethod.value,
    items: gioHang.map((mon) => ({
      product_id: Number(mon.product_id),
      quantity: Number(mon.quantity),
      note: (mon.note || "").trim()
    }))
  };

  console.log("Payload gửi POST /api/orders:", JSON.stringify(payload, null, 2));

  const response = await fetch("/api/orders", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });

  let result = {};
  try {
    result = await response.json();
  } catch (_err) {
    result = {};
  }

  if (response.status !== 201) {
    throw new Error(
      result.error || result.message || `Không tạo được đơn (HTTP ${response.status})`
    );
  }

  return { result, payload };
}

async function handleCreateOrder() {
  clearMessages();
  const cardNumber = (elCardNumber.value || "").trim();

  const validationError = validateOrderBeforeSend(cardNumber);
  if (validationError) {
    showError(validationError);
    return;
  }

  elBtnCreateOrder.disabled = true;
  try {
    const orderTypeEl = document.getElementById("order-type");
    const isTakeaway = orderTypeEl && orderTypeEl.value === "TAKEAWAY";
    const { result, payload } = await taoDon(cardNumber, cart);
    if (isTakeaway) {
      await fetch("/api/sessions/" + encodeURIComponent(payload.card_number) + "/location", {
        method: "PATCH", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ location: "Mang đi" })
      }).catch(() => {});
      payload.order_type_label = "Mang đi";
    } else { payload.order_type_label = "Tại quán"; }
    const totalCalculated = calculateTotal();
    const paymentLabel = { CASH: "Ti\u1ec1n m\u1eb7t", TRANSFER: "Chuy\u1ec3n kho\u1ea3n", CARD: "Th\u1ebb" }[payload.payment_method] || payload.payment_method;
    const orderCode = result && result.order_id ? `#${result.order_id}` : "";
    const serverTotal = result && typeof result.total_amount === "number" ? result.total_amount : totalCalculated;
    showSuccess(
      `T\u1ea1o \u0111\u01a1n ${orderCode} th\u00e0nh c\u00f4ng! Th\u1ebb: ${payload.card_number} \u2022 Thanh to\u00e1n: ${paymentLabel} \u2022 T\u1ed5ng ti\u1ec1n: ${formatVND(serverTotal)}`
    );
    showReceiptModal(result, payload, totalCalculated);cart = [];
    elCardNumber.value = "";
    renderCart();
  } catch (err) {
    showError(err.message || "Không tạo được đơn.");
  } finally {
    elBtnCreateOrder.disabled = false;
  }
}


function ensureReceiptModal() {
  if (document.getElementById("receipt-overlay")) return;
  const style = document.createElement("style");
  style.textContent = `
    #receipt-overlay{position:fixed;inset:0;background:rgba(0,0,0,.45);display:none;align-items:center;justify-content:center;z-index:9999;padding:16px}
    #receipt-overlay.open{display:flex}
    .receipt-box{background:#fff;width:100%;max-width:340px;border-radius:12px;padding:20px;box-shadow:0 16px 40px rgba(0,0,0,.22);font-family:Consolas,'Courier New',monospace;color:#1f1f1f}
    .receipt-head{text-align:center;border-bottom:1px dashed #999;padding-bottom:10px;margin-bottom:10px}
    .receipt-head h3{margin:0;font-size:18px;letter-spacing:1px}
    .receipt-head p{margin:3px 0 0;font-size:12px;color:#555}
    .receipt-meta{font-size:12px;line-height:1.6;border-bottom:1px dashed #999;padding-bottom:8px;margin-bottom:8px}
    .receipt-table{width:100%;border-collapse:collapse;font-size:12px}
    .receipt-table th{text-align:left;border-bottom:1px solid #ddd;padding:4px 0}
    .receipt-table td{padding:5px 0;vertical-align:top}
    .receipt-table .num{text-align:right;white-space:nowrap}
    .receipt-note{font-size:11px;color:#666;font-style:italic}
    .receipt-total{display:flex;justify-content:space-between;font-size:15px;font-weight:700;border-top:1px dashed #999;margin-top:8px;padding-top:8px}
    .receipt-foot{text-align:center;font-size:11px;color:#666;margin-top:10px}
    .receipt-actions{display:flex;gap:8px;margin-top:14px}
    .receipt-actions button{flex:1;padding:10px;border:0;border-radius:8px;font-weight:600;cursor:pointer;font-family:system-ui,sans-serif}
    .btn-print{background:#5c3a21;color:#fff}
    .btn-close{background:#eee;color:#333}
    @media print{
      body *{visibility:hidden}
      #receipt-overlay,#receipt-overlay *{visibility:visible}
      #receipt-overlay{position:static;background:none;display:block!important;padding:0}
      .receipt-box{box-shadow:none;max-width:80mm;margin:0 auto;padding:8px}
      .receipt-actions{display:none!important}
    }
  `;
  document.head.appendChild(style);
  const overlay = document.createElement("div");
  overlay.id = "receipt-overlay";
  overlay.innerHTML = `<div class="receipt-box" id="receipt-content"></div>`;
  overlay.addEventListener("click", (e) => {
    if (e.target === overlay) overlay.classList.remove("open");
  });
  document.body.appendChild(overlay);
}

function showReceiptModal(result, payload, fallbackTotal) {
  ensureReceiptModal();
  const paymentMap = { CASH: "Ti\u1ec1n m\u1eb7t", TRANSFER: "Chuy\u1ec3n kho\u1ea3n", CARD: "Th\u1ebb" };
  const payLabel = paymentMap[payload.payment_method] || payload.payment_method || "Ti\u1ec1n m\u1eb7t";
  const orderId = result && result.order_id ? `#${result.order_id}` : "";
  const items = Array.isArray(result && result.items) && result.items.length > 0 ? result.items : payload.items;
  const total = result && typeof result.total_amount === "number" ? result.total_amount : fallbackTotal;
  const nowStr = new Date().toLocaleString("vi-VN");
  const rowsHtml = items.map((it) => {
    const qty = Number(it.quantity) || 1;
    const unit = Number(it.unit_price) || 0;
    const sub = typeof it.subtotal === "number" ? it.subtotal : unit * qty;
    const name = escapeHtml(it.name || `M\u00f3n #${it.product_id}`);
    const note = (it.note || "").trim();
    return `<tr>
      <td>${name}${note ? `<div class="receipt-note">* ${escapeHtml(note)}</div>` : ""}</td>
      <td class="num">${qty}</td>
      <td class="num">${formatVND(sub)}</td>
    </tr>`;
  }).join("");

  const box = document.getElementById("receipt-content");
  box.innerHTML = `
    <div class="receipt-head">
      <h3>LAPH CAFE</h3>
      <p>H\u00d3A \u0110\u01a0N THANH TO\u00c1N</p>
    </div>
    <div class="receipt-meta">
      <div><strong>\u0110\u01a1n:</strong> ${escapeHtml(orderId)} &nbsp;|&nbsp; <strong>Th\u1ebb:</strong> ${escapeHtml(payload.card_number)}</div>
      <div><strong>Thanh to\u00e1n:</strong> ${escapeHtml(payLabel)} &nbsp;|&nbsp; <strong>H\u00ecnh th\u1ee9c:</strong> ${escapeHtml(payload.order_type_label || "T\u1ea1i qu\u00e1n")}</div>
      <div><strong>Th\u1eddi gian:</strong> ${escapeHtml(nowStr)}</div>
    </div>
    <table class="receipt-table">
      <thead><tr><th>M\u00f3n</th><th class="num">SL</th><th class="num">Ti\u1ec1n</th></tr></thead>
      <tbody>${rowsHtml}</tbody>
    </table>
    <div class="receipt-total"><span>T\u1ed4NG C\u1ed8NG</span><span>${formatVND(total)}</span></div>
    <div class="receipt-foot">C\u1ea3m \u01a1n qu\u00fd kh\u00e1ch \u0111\u00e3 gh\u00e9 LAPH CAFE!</div>
    <div class="receipt-actions">
      <button type="button" class="btn-print" id="btn-print-receipt">In h\u00f3a \u0111\u01a1n</button>
      <button type="button" class="btn-close" id="btn-close-receipt">\u0110\u00f3ng</button>
    </div>
  `;
  document.getElementById("btn-print-receipt").addEventListener("click", () => window.print());
  document.getElementById("btn-close-receipt").addEventListener("click", () => {
    document.getElementById("receipt-overlay").classList.remove("open");
  });
  document.getElementById("receipt-overlay").classList.add("open");
}

function escapeHtml(text) {
  return String(text)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

// Gắn sự kiện
elSearchInput.addEventListener("input", renderMenu);
document.getElementById("category-filter").addEventListener("change", renderMenu);
elBtnReloadMenu.addEventListener("click", loadMenu);
elBtnCreateOrder.addEventListener("click", handleCreateOrder);
elBtnClearCart.addEventListener("click", () => {
  clearMessages();
  cart = [];
  renderCart();
});

// Khởi tạo ban đầu
loadMenu();
renderCart();