const {lessons, quiz, glossary} = window.DATA;
const app = document.getElementById("app");
const store = {
  get() { try { return JSON.parse(localStorage.getItem("done")) || []; } catch { return []; } },
  set(v) { try { localStorage.setItem("done", JSON.stringify(v)); } catch {} },
  last() { try { return localStorage.getItem("last"); } catch { return null; } },
  setLast(id) { try { localStorage.setItem("last", id); } catch {} },
  ticks(id) { try { return JSON.parse(localStorage.getItem("ticks:" + id)) || {}; } catch { return {}; } },
  setTicks(id, v) { try { localStorage.setItem("ticks:" + id, JSON.stringify(v)); } catch {} }
};
let done = store.get();

const WEEKS = {
  0: "Nền tảng cho người mới (tự biên soạn)",
  1: "Python, OpenAI API & lý thuyết LLM",
  2: "OpenAI API nâng cao & Llama 3",
  3: "Embeddings, Vector Database & đa phương thức",
  4: "LangChain & RAG",
  5: "RAG nâng cao, Agent, AI có trách nhiệm, Triển khai, MCP, ROI & Phỏng vấn"
};
const ASSIGNMENTS = [
  ["01", "Command-Line Task Manager in Python", "a01_task_manager.py", "Thêm, liệt kê, hoàn thành, xóa; lưu JSON.", "01-python"],
  ["02", "Automotive: Prompt-Driven Agent cho Work Instructions", "a02_work_instructions.py", "Prompt có vai trò, định dạng, không bịa thông số.", "02-openai-api"],
  ["03", "AI Meeting Summarizer dùng Azure OpenAI", "a03_meeting_summarizer.py", "Trả JSON: tóm tắt, quyết định, việc cần làm.", "02-openai-api"],
  ["04", "Azure OpenAI: Function Calling, Batching, Retry", "a04_tools_batch_retry.py", "Vòng lặp tool, chia lô, backoff.", "05-production"],
  ["05", "Resume Generation dùng Llama 3", "a05_resume_llama3.py", "Sinh CV Markdown từ dữ liệu cho sẵn.", "06-llama3"],
  ["06", "Logistics: phân loại nguyên nhân trễ từ log bảo trì", "a06_delay_classifier.py", "Phân loại theo nhãn cố định, validate JSON.", "06-llama3"]
];

function lessonRow(l, n) {
  const ok = done.includes(l.id);
  return `<div class="lrow ${ok ? "done" : ""}"><span class="n">${ok ? "✓" : n}</span>
    <a href="#/lesson/${l.id}">${l.title}</a><span class="tag ${l.official ? "on" : ""}">${l.session}</span></div>`;
}

function home() {
  const count = lessons.filter(l => done.includes(l.id)).length;
  const pct = Math.round(100 * count / lessons.length);
  const last = lessons.find(l => l.id === store.last());
  const next = lessons.find(l => !done.includes(l.id)) || lessons[0];
  const resume = last && !done.includes(last.id) ? last : next;
  app.innerHTML = `<section class="hero">
      <h1>Lộ trình AI Application Engineer</h1>
      <p>Học AI từ con số 0 đến xây và vận hành ứng dụng thật, theo <b>một lộ trình duy nhất</b>. Người không viết code vẫn đi cùng được.</p>
      <div class="meter" role="progressbar" aria-valuenow="${pct}" aria-valuemin="0" aria-valuemax="100"><i style="width:${pct}%"></i></div>
      <p class="mute">Đã học ${count}/${lessons.length} bài (${pct}%)</p>
      <div class="actions">
        <a class="btn" href="#/lesson/${resume.id}">${count ? "Tiếp tục học" : "Bắt đầu học"} <small style="font-weight:400">· ${resume.title}</small></a>
        <a class="btn ghost" href="#/lesson/00-start-here">Bản đồ khóa học</a>
        <a class="btn ghost" href="#/glossary">Từ điển thuật ngữ</a>
      </div>
    </section>
    <p class="mute">Tuần 1-2 theo lịch khóa học. Tuần 0, tuần 3-5 và các bài gắn nhãn "Tự đề xuất" hoặc "Ôn tập bổ sung" được biên soạn thêm, không phải lịch chính thức. Trước khi bắt đầu nên làm Pre-Assessment (iMocha) để biết mình đang ở đâu.</p>
    <input id="lsearch" type="search" placeholder="Tìm bài học..." aria-label="Tìm bài học">
    <div id="weeks"></div>`;
  const draw = (q) => {
    q = q.trim().toLowerCase();
    document.getElementById("weeks").innerHTML = Object.entries(WEEKS).map(([w, name]) => {
      const all = lessons.filter(l => l.week == w);
      const list = all.filter(l => !q || l.title.toLowerCase().includes(q));
      if (!list.length) return "";
      const d = all.filter(l => done.includes(l.id)).length;
      return `<section class="week"><h2>Tuần ${w}: ${name} <small>${d}/${all.length} bài</small></h2>${
        list.map(l => lessonRow(l, all.indexOf(l) + 1)).join("")}</section>`;
    }).join("") || '<p class="mute">Không có bài nào khớp.</p>';
  };
  draw("");
  document.getElementById("lsearch").oninput = e => draw(e.target.value);
}

function readingMinutes(html) {
  const words = html.replace(/<pre[\s\S]*?<\/pre>/g, " ").replace(/<[^>]+>/g, " ").split(/\s+/).length;
  return Math.max(1, Math.round(words / 180));
}

function lesson(id) {
  const i = lessons.findIndex(l => l.id === id);
  if (i < 0) return home();
  const l = lessons[i], prev = lessons[i - 1], next = lessons[i + 1];
  store.setLast(id);
  app.innerHTML = `<p class="eyebrow"><a href="#/">Lộ trình</a> › Tuần ${l.week} <span class="tag ${l.official ? "on" : ""}">${l.session}</span></p>
    <h1>${l.title}</h1>
    <div class="meta"><span>Khoảng ${readingMinutes(l.html)} phút đọc</span><span>Bài ${i + 1}/${lessons.length}</span>
      ${done.includes(id) ? "<span>✓ Đã học</span>" : ""}</div>
    <div class="lesson-layout"><article class="article">${l.html}
      <div class="finish"><label><input type="checkbox" data-id="${l.id}" ${done.includes(l.id) ? "checked" : ""}> Đánh dấu đã học xong bài này</label></div>
      <div class="pager"><span>${prev ? `<a href="#/lesson/${prev.id}"><small>← Bài trước</small>${prev.title}</a>` : ""}</span>
      <span>${next ? `<a class="next" href="#/lesson/${next.id}"><small>Bài tiếp →</small>${next.title}</a>` : ""}</span></div>
    </article><aside class="toc" aria-label="Mục lục"></aside></div>`;
  const article = app.querySelector(".article");
  // mục lục từ các tiêu đề h2
  const heads = [...article.querySelectorAll("h2")];
  heads.forEach((h, k) => h.id = "sec" + k);
  const links = heads.map((h, k) => `<a href="#/lesson/${id}" data-sec="sec${k}">${h.textContent}</a>`).join("");
  if (heads.length) {
    app.querySelector(".toc").innerHTML = "<b>Trong bài này</b>" + links;
    article.insertAdjacentHTML("beforebegin", `<details class="toc-m"><summary>Mục lục (${heads.length})</summary>${links}</details>`);
    app.querySelectorAll("[data-sec]").forEach(a => a.onclick = e => {
      e.preventDefault();
      document.getElementById(a.dataset.sec).scrollIntoView();
      const d = a.closest("details"); if (d) d.open = false;
    });
  }
  // khối code: nhãn ngôn ngữ và nút copy
  article.querySelectorAll("pre").forEach(pre => {
    const code = pre.textContent, b = document.createElement("button");
    const m = (pre.querySelector("code")?.className || "").match(/language-(\w+)/);
    if (m) pre.insertAdjacentHTML("afterbegin", `<span class="lang">${m[1]}</span>`);
    b.textContent = "Copy"; b.type = "button";
    b.onclick = () => navigator.clipboard.writeText(code).then(() => b.textContent = "Đã copy");
    pre.appendChild(b);
  });
  // danh sách tự kiểm tra "[ ]" thành ô tích, nhớ theo từng bài
  const ticks = store.ticks(id);
  let k = 0;
  article.querySelectorAll("li").forEach(li => {
    const first = li.firstChild;
    if (first && first.nodeType === 3 && /^\s*(\[( |x)\]|☐)\s/.test(first.textContent)) {
      const idx = k++;
      first.textContent = first.textContent.replace(/^\s*(\[( |x)\]|☐)\s/, "");
      const box = document.createElement("input");
      box.type = "checkbox"; box.checked = !!ticks[idx];
      box.onchange = () => { ticks[idx] = box.checked; store.setTicks(id, ticks); li.classList.toggle("ticked", box.checked); };
      const label = document.createElement("label");
      while (li.firstChild) label.appendChild(li.firstChild);
      li.append(box, label); li.classList.add("chk"); li.classList.toggle("ticked", box.checked);
    }
  });
  // đánh dấu mục đang đọc trong mục lục
  if (heads.length && "IntersectionObserver" in window) {
    const obs = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) app.querySelectorAll(".toc a").forEach(a => a.classList.toggle("on", a.dataset.sec === e.target.id));
    }), {rootMargin: "-80px 0px -70% 0px"});
    heads.forEach(h => obs.observe(h));
  }
}

function assignments() {
  app.innerHTML = `<h1>Assignment</h1><p class="mute">Tên bài theo lịch khóa. Yêu cầu chi tiết và code mẫu là gợi ý tự soạn; hãy đối chiếu đề chính thức trước khi nộp.</p>` +
    ASSIGNMENTS.map(([n, title, file, desc, l]) => `<div class="card"><b>Assignment ${n}: ${title}</b><br>${desc}<br>
      Code mẫu: <a href="examples/${file}">examples/${file}</a> · <a href="#/lesson/${l}">Bài liên quan</a></div>`).join("");
}

function glossaryPage(term = "") {
  const card = ([n, t, w]) => `<div class="card"><b>${n}</b> <span class="tag">Tuần ${w}</span><br>${t}</div>`;
  const render = (keep) => {
    const q = keep.trim().toLowerCase();
    const items = glossary.filter(([n, t]) => !q || (n + " " + t).toLowerCase().includes(q));
    if (!items.length) return '<p class="mute">Không tìm thấy.</p>';
    if (q) return items.map(card).join("");
    return Object.entries(WEEKS).map(([w, name]) => {
      const part = items.filter(i => i[2] == w).sort((a, b) => a[0].localeCompare(b[0]));
      return part.length ? `<h2>Tuần ${w}: ${name}</h2>${part.map(card).join("")}` : "";
    }).join("");
  };
  app.innerHTML = `<h1>Từ điển thuật ngữ</h1>
    <p>Trang này giải thích mọi thuật ngữ trong khóa. Từ chuyên ngành được <b>giữ nguyên từ gốc tiếng Anh</b> (vì bạn sẽ gặp đúng từ đó ở tài liệu và công cụ), kèm nghĩa tiếng Việt dễ hiểu. Không cần tra ở nơi khác.</p>
    <p class="mute">${glossary.length} thuật ngữ, xếp theo tuần bắt đầu dùng. Gõ vào ô tìm để lọc theo từ gốc hoặc theo nghĩa.</p>
    <input id="gsearch" type="search" placeholder="Tìm thuật ngữ..." value="${term.replace(/"/g, "&quot;")}" aria-label="Tìm thuật ngữ">
    <div id="glist">${render(term)}</div>`;
  const input = document.getElementById("gsearch");
  input.oninput = () => { document.getElementById("glist").innerHTML = render(input.value); };
}

function quizPage(topic = "") {
  const items = quiz.filter(q => !topic || q[0] === topic);
  let right = 0, answered = 0;
  app.innerHTML = `<h1>Quiz ôn tập</h1>
    <select id="topic"><option value="">Tất cả chủ đề</option>${[...new Set(quiz.map(q => q[0]))].map(t =>
      `<option ${t === topic ? "selected" : ""}>${t}</option>`).join("")}</select>
    <p id="score" class="mute">0/${items.length} câu đã trả lời</p>`;
  document.getElementById("topic").onchange = e => quizPage(e.target.value);
  items.forEach(([tag, question, options, answer, why], n) => {
    const card = document.createElement("div");
    card.className = "card";
    card.innerHTML = `<span class="tag">${tag}</span><p><b>${n + 1}. ${question}</b></p>`;
    const order = options.map((_, i) => i).sort(() => Math.random() - .5);
    order.forEach(i => {
      const b = document.createElement("button");
      b.className = "opt";
      b.textContent = options[i];
      b.dataset.i = i;
      b.onclick = () => {
        card.querySelectorAll("button").forEach(x => {
          x.disabled = true;
          if (+x.dataset.i === answer) x.classList.add("ok");
        });
        if (i === answer) right++; else b.classList.add("bad");
        answered++;
        card.insertAdjacentHTML("beforeend", `<p class="mute">${why}</p>`);
        document.getElementById("score").textContent = `${answered}/${items.length} câu đã trả lời · đúng ${right}`;
      };
      card.appendChild(b);
    });
    app.appendChild(card);
  });
}

function route() {
  const [, page, id] = location.hash.split("/");
  if (page === "lesson") lesson(id);
  else if (page === "assignments") assignments();
  else if (page === "quiz") quizPage();
  else if (page === "glossary") glossaryPage();
  else home();
  app.classList.toggle("narrow", page !== "lesson" && page !== undefined && page !== "");
  document.querySelectorAll("nav a").forEach(a => a.classList.toggle("on", a.dataset.nav === (page || "")));
  document.title = (page === "lesson" ? (lessons.find(l => l.id === id)?.title || "Bài học") + " - " : "") + "AI Engineer 112026";
  window.scrollTo(0, 0);
  updateBar();
}

function updateBar() {
  const h = document.documentElement, max = h.scrollHeight - h.clientHeight;
  document.getElementById("progress").style.width = max > 0 ? Math.min(100, 100 * h.scrollTop / max) + "%" : "0";
}
window.addEventListener("scroll", updateBar, {passive: true});

const themeBtn = document.getElementById("theme");
try { const t = localStorage.getItem("theme"); if (t) document.documentElement.dataset.theme = t; } catch {}
themeBtn.onclick = () => {
  const cur = document.documentElement.dataset.theme ||
    (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  const nx = cur === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = nx;
  try { localStorage.setItem("theme", nx); } catch {}
};

app.addEventListener("change", e => {
  const id = e.target.dataset.id;
  if (!id) return;
  done = e.target.checked ? [...new Set([...done, id])] : done.filter(x => x !== id);
  store.set(done);
  if (!location.hash.startsWith("#/lesson")) home();
});
window.addEventListener("hashchange", route);
route();
