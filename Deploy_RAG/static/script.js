const $ = (s) => document.querySelector(s);
const chat = $("#chat"), messages = $("#messages"), welcome = $("#welcome");
const input = $("#input"), send = $("#send"), historyEl = $("#history");

let chats = [];
try { chats = JSON.parse(localStorage.getItem("rag_chats") || "[]"); } catch (e) {}
let current = null;

const save = () => { try { localStorage.setItem("rag_chats", JSON.stringify(chats)); } catch (e) {} };
const esc = (t) => t.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const fmt = (t) => esc(t).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");

function renderHistory() {
  historyEl.innerHTML = "";
  chats.forEach((c) => {
    const row = document.createElement("div");
    row.className = "hist-row" + (c === current ? " active" : "");
    const b = document.createElement("button");
    b.className = "hist-title";
    b.textContent = c.title;
    b.onclick = () => { openChat(c); $("#sidebar").classList.remove("open"); };
    const del = document.createElement("button");
    del.className = "hist-del";
    del.textContent = "×";
    del.title = "Delete this chat";
    del.setAttribute("aria-label", "Delete chat: " + c.title);
    del.onclick = (e) => { e.stopPropagation(); deleteChat(c); };
    row.append(b, del);
    historyEl.appendChild(row);
  });
  $("#clearAll").style.display = chats.length ? "" : "none";
}

function deleteChat(c) {
  chats = chats.filter((x) => x !== c);
  save();
  if (c === current) newChat(); else renderHistory();
}

function clearAll() {
  if (!chats.length || !confirm("Delete all saved chats? This cannot be undone.")) return;
  chats = [];
  save();
  newChat();
}

function addMessage(role, text, sources, isError) {
  welcome.style.display = "none";
  const row = document.createElement("div");
  row.className = "msg " + (role === "user" ? "user" : "bot") + (isError ? " error" : "");
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.innerHTML = fmt(text);
  if (sources && sources.length) {
    const d = document.createElement("details");
    d.className = "sources";
    d.innerHTML = "<summary>Sources (" + sources.length + " transcript sections)</summary>" +
      sources.map((s) =>
        '<div class="src"><b>Video ' + esc(s.number) + ": " + esc(s.title) + "</b>" +
        '<span class="time">' + esc(s.start) + " – " + esc(s.end) + "</span><p>" + esc(s.text) + "</p></div>").join("");
    bubble.appendChild(d);
  }
  row.appendChild(bubble);
  messages.appendChild(row);
  chat.scrollTop = chat.scrollHeight;
  return row;
}

function openChat(c) {
  current = c;
  messages.innerHTML = "";
  welcome.style.display = c.items.length ? "none" : "";
  c.items.forEach((m) => addMessage(m.role, m.text, m.sources, m.error));
  renderHistory();
}

function newChat() {
  // Not added to the history list until the first question is sent
  current = { title: "New chat", items: [] };
  openChat(current);
  input.focus();
}

async function ask(text) {
  if (!text.trim() || send.disabled) return;
  if (!current) newChat();
  if (!current.items.length) current.title = text.slice(0, 40);
  if (!chats.includes(current)) chats.unshift(current);
  current.items.push({ role: "user", text });
  addMessage("user", text);
  input.value = ""; input.style.height = "auto";
  send.disabled = true;
  renderHistory();

  const typing = addMessage("bot", "");
  typing.querySelector(".bubble").innerHTML = '<span class="dots"><i></i><i></i><i></i></span>';
  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text }),
    });
    const data = await res.json();
    typing.remove();
    if (!res.ok) {
      current.items.push({ role: "bot", text: data.error, error: true });
      addMessage("bot", data.error, null, true);
    } else {
      current.items.push({ role: "bot", text: data.answer, sources: data.sources });
      addMessage("bot", data.answer, data.sources);
    }
  } catch (e) {
    typing.remove();
    const msg = "Could not reach the server. Make sure the Flask app is running.";
    current.items.push({ role: "bot", text: msg, error: true });
    addMessage("bot", msg, null, true);
  }
  save();
  send.disabled = false;
  input.focus();
}

$("#composer").addEventListener("submit", (e) => { e.preventDefault(); ask(input.value); });
input.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); ask(input.value); }
});
input.addEventListener("input", () => {
  input.style.height = "auto";
  input.style.height = Math.min(input.scrollHeight, 180) + "px";
});
document.querySelectorAll(".chip").forEach((b) => (b.onclick = () => ask(b.textContent)));
$("#newChat").onclick = () => { newChat(); $("#sidebar").classList.remove("open"); };
$("#clearAll").onclick = clearAll;
$("#menu").onclick = () => $("#sidebar").classList.toggle("open");

// Every page load starts a fresh chat; earlier chats stay in the sidebar
newChat();
