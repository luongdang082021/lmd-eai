const {lessons, quiz, glossary} = window.DATA;
const app = document.getElementById("app");
const store = {
  get() { try { return JSON.parse(localStorage.getItem("done")) || []; } catch { return []; } },
  set(v) { try { localStorage.setItem("done", JSON.stringify(v)); } catch {} }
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

function lessonRow(l) {
  return `<div class="card row"><input type="checkbox" data-id="${l.id}" aria-label="Đã học" ${done.includes(l.id) ? "checked" : ""}>
    <a href="#/lesson/${l.id}">${l.title}</a><span class="tag ${l.official ? "on" : ""}">${l.session}</span></div>`;
}

function home() {
  const count = lessons.filter(l => done.includes(l.id)).length;
  app.innerHTML = `<h1>Lộ trình AI Application Engineer</h1>
    <p class="mute">Tuần 1-2 theo lịch khóa học. Tuần 0 (nền tảng cho người mới), tuần 3-5 và các bài gắn nhãn "Tự đề xuất" / "Ôn tập bổ sung" được biên soạn thêm, không phải lịch chính thức.</p>
    <progress max="${lessons.length}" value="${count}"></progress><p class="mute">Đã học ${count}/${lessons.length} bài</p>
    <div class="card"><b>Mới hoàn toàn?</b> Bắt đầu với <a href="#/lesson/00-start-here">bản đồ học AI từ con số 0</a>, rồi làm lần lượt các bài Tuần 0. Gặp từ lạ thì tra <a href="#/glossary">Từ điển thuật ngữ</a>.</div>
    <div class="card"><b>Trước khi bắt đầu: Pre-Assessment (iMocha)</b><br>Đánh giá AI Awareness, mức sẵn sàng phát triển ứng dụng LLM, Coding, tiếng Anh và SDLC để tìm lỗ hổng kiến thức.</div>
    ${Object.entries(WEEKS).map(([w, name]) =>
      `<h2>Tuần ${w}: ${name}</h2>${lessons.filter(l => l.week == w).map(lessonRow).join("")}`).join("")}`;
}

function lesson(id) {
  const i = lessons.findIndex(l => l.id === id);
  if (i < 0) return home();
  const l = lessons[i], prev = lessons[i - 1], next = lessons[i + 1];
  app.innerHTML = `<p class="mute">Tuần ${l.week} · ${l.session}</p><h1>${l.title}</h1>${l.html}
    <p><label><input type="checkbox" data-id="${l.id}" ${done.includes(l.id) ? "checked" : ""}> Đã học xong bài này</label></p>
    <div class="pager"><span>${prev ? `<a href="#/lesson/${prev.id}">← ${prev.title}</a>` : ""}</span>
    <span>${next ? `<a href="#/lesson/${next.id}">${next.title} →</a>` : ""}</span></div>`;
  app.querySelectorAll("pre").forEach(pre => {
    const code = pre.textContent, b = document.createElement("button");
    b.textContent = "Copy";
    b.onclick = () => navigator.clipboard.writeText(code).then(() => b.textContent = "Đã copy");
    pre.appendChild(b);
  });
}

function assignments() {
  app.innerHTML = `<h1>Assignment</h1><p class="mute">Tên bài theo lịch khóa. Yêu cầu chi tiết và code mẫu là gợi ý tự soạn; hãy đối chiếu đề chính thức trước khi nộp.</p>` +
    ASSIGNMENTS.map(([n, title, file, desc, l]) => `<div class="card"><b>Assignment ${n}: ${title}</b><br>${desc}<br>
      Code mẫu: <a href="examples/${file}">examples/${file}</a> · <a href="#/lesson/${l}">Bài liên quan</a></div>`).join("");
}

function glossaryPage(term = "") {
  const q = term.trim().toLowerCase();
  const items = glossary.filter(([name, text]) => !q || (name + " " + text).toLowerCase().includes(q));
  app.innerHTML = `<h1>Từ điển thuật ngữ</h1>
    <p class="mute">${glossary.length} thuật ngữ; số tuần ghi bên phải là nơi bắt đầu dùng. Nội dung tự biên soạn.</p>
    <input id="gsearch" type="search" placeholder="Tìm thuật ngữ..." value="${term.replace(/"/g, "&quot;")}" aria-label="Tìm thuật ngữ">
    <div id="glist">${items.map(([name, text, week]) =>
      `<div class="card"><b>${name}</b> <span class="tag">Tuần ${week}</span><br>${text}</div>`).join("") ||
      '<p class="mute">Không tìm thấy.</p>'}</div>`;
  const input = document.getElementById("gsearch");
  input.oninput = () => {
    const keep = input.value;
    const list = glossary.filter(([n, t]) => (n + " " + t).toLowerCase().includes(keep.trim().toLowerCase()));
    document.getElementById("glist").innerHTML = list.map(([n, t, w]) =>
      `<div class="card"><b>${n}</b> <span class="tag">Tuần ${w}</span><br>${t}</div>`).join("") ||
      '<p class="mute">Không tìm thấy.</p>';
  };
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
  window.scrollTo(0, 0);
}

app.addEventListener("change", e => {
  const id = e.target.dataset.id;
  if (!id) return;
  done = e.target.checked ? [...new Set([...done, id])] : done.filter(x => x !== id);
  store.set(done);
  if (!location.hash.startsWith("#/lesson")) home();
});
window.addEventListener("hashchange", route);
route();
