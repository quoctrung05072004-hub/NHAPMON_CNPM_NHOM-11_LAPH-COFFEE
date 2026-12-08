// Dữ liệu menu mẫu dùng khi GET /api/products chưa sẵn sàng hoặc đang test độc lập
const SAMPLE_PRODUCTS = [
  { id: 1, name: "Cà phê sữa đá", price: 25000, available: true, stock: 20 },
  { id: 2, name: "Trà đào cam sả", price: 32000, available: true, stock: 15 },
  { id: 3, name: "Bạc xỉu", price: 28000, available: true, stock: 12 },
  { id: 4, name: "Matcha latte", price: 38000, available: false, stock: 0 },
  { id: 5, name: "Trà tắc mật ong", price: 22000, available: true, stock: 25 }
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
      available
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
    elMenuSourceBadge.textContent = "Nguồn menu: Dữ liệu mẫu";
  }
  renderMenu();
}

function renderMenu() {
  const keyword = (elSearchInput.value || "").trim().toLowerCase();
  const filtered = products.filter((p) =>
    p.name.toLowerCase().includes(keyword)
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
    card_number: soThe,
    items: gioHang.map((mon) => ({
      product_id: mon.product_id,
      quantity: Number(mon.quantity),
      note: mon.note || ""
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

  if (!response.ok) {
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
    const { result, payload } = await taoDon(cardNumber, cart);
    const totalCalculated = calculateTotal();
    showSuccess(
      `Tạo đơn thành công! Tổng tiền: ${formatVND(totalCalculated)}\n` +
        `Dữ liệu đã gửi:\n${JSON.stringify(payload, null, 2)}` +
        (result && Object.keys(result).length > 0
          ? `\nPhản hồi API:\n${JSON.stringify(result, null, 2)}`
          : "")
    );
    cart = [];
    elCardNumber.value = "";
    renderCart();
  } catch (err) {
    showError(err.message || "Không tạo được đơn.");
  } finally {
    elBtnCreateOrder.disabled = false;
  }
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