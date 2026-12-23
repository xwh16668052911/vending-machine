// 自动贩卖机前端逻辑（纯浏览器原生 JS，无第三方依赖）

const ACCEPTED_COINS = [0.5, 1, 2, 5, 10, 20];

let products = [
  { code: "A1", name: "可乐",   emoji: "🥤", price: 3.5, stock: 10 },
  { code: "A2", name: "矿泉水", emoji: "💧", price: 2.0, stock: 15 },
  { code: "A3", name: "薯片",   emoji: "🥔", price: 5.0, stock: 8  },
  { code: "B1", name: "巧克力", emoji: "🍫", price: 6.5, stock: 6  },
  { code: "B2", name: "咖啡",   emoji: "☕", price: 8.0, stock: 5  },
  { code: "B3", name: "口香糖", emoji: "🟢", price: 3.0, stock: 12 },
];

let balance = 0;
let records = [];

const balanceEl = document.getElementById("balance");
const goodsGrid = document.getElementById("goodsGrid");
const recordList = document.getElementById("recordList");
const toastEl = document.getElementById("toast");

function formatMoney(n) {
  return n.toFixed(2);
}

function showToast(message) {
  toastEl.textContent = message;
  toastEl.classList.add("show");
  clearTimeout(showToast._timer);
  showToast._timer = setTimeout(() => toastEl.classList.remove("show"), 1800);
}

function renderBalance() {
  balanceEl.textContent = formatMoney(balance);
}

function renderGoods() {
  goodsGrid.innerHTML = "";
  products.forEach((p) => {
    const card = document.createElement("div");
    const soldOut = p.stock <= 0;
    card.className = "goods-card" + (soldOut ? " disabled" : "");
    card.innerHTML = `
      <div class="goods-emoji">${p.emoji}</div>
      <div class="goods-name">${p.name}</div>
      <div class="goods-price">${formatMoney(p.price)} 元</div>
      <div class="goods-stock">${soldOut ? "已售罄" : `库存 ${p.stock}`}</div>
    `;
    if (!soldOut) {
      card.addEventListener("click", () => purchase(p.code));
    }
    goodsGrid.appendChild(card);
  });
}

function renderRecords() {
  recordList.innerHTML = "";
  if (records.length === 0) {
    recordList.innerHTML = '<li class="record-empty">暂无交易记录</li>';
    return;
  }
  records.forEach((r) => {
    const li = document.createElement("li");
    li.innerHTML = `
      <span>${r.emoji} ${r.name}（${r.code}）扣款 ${formatMoney(r.price)} 元</span>
      <span class="record-time">${r.time}　找零余额 ${formatMoney(r.change)}</span>
    `;
    recordList.appendChild(li);
  });
}

function renderAll() {
  renderBalance();
  renderGoods();
  renderRecords();
}

function insertMoney(amount) {
  if (!ACCEPTED_COINS.includes(amount)) {
    showToast("不支持该面额");
    return;
  }
  balance = Math.round((balance + amount) * 100) / 100;
  showToast(`已投入 ${formatMoney(amount)} 元，余额 ${formatMoney(balance)} 元`);
  renderAll();
}

function purchase(code) {
  const p = products.find((item) => item.code === code);
  if (!p) {
    showToast("商品不存在");
    return;
  }
  if (p.stock <= 0) {
    showToast(`${p.name} 已售罄`);
    return;
  }
  if (balance < p.price) {
    showToast(`余额不足，${p.name} 单价 ${formatMoney(p.price)} 元`);
    return;
  }

  balance = Math.round((balance - p.price) * 100) / 100;
  p.stock -= 1;

  const now = new Date();
  const time = now.toLocaleString("zh-CN", { hour12: false });
  records.unshift({
    time,
    code: p.code,
    name: p.name,
    emoji: p.emoji,
    price: p.price,
    change: balance,
  });

  showToast(`已出货：${p.emoji} ${p.name}，扣款 ${formatMoney(p.price)} 元`);
  renderAll();
}

function refund() {
  if (balance <= 0) {
    showToast("当前没有可退余额");
    return;
  }
  const change = balance;
  balance = 0;
  showToast(`已退还 ${formatMoney(change)} 元`);
  renderAll();
}

// 事件绑定
document.getElementById("coinButtons").addEventListener("click", (e) => {
  const btn = e.target.closest(".coin");
  if (!btn) return;
  insertMoney(Number(btn.dataset.amount));
});

document.getElementById("refundBtn").addEventListener("click", refund);
document.getElementById("clearRecordBtn").addEventListener("click", () => {
  records = [];
  showToast("交易记录已清空");
  renderAll();
});

renderAll();
