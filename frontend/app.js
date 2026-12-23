// Set this to your deployed API URL when accessing the frontend from another host.
const API_BASE_URL = "http://localhost:8000";
const PAGE_SIZE = 10;

const $ = (id) => document.getElementById(id);
const state = {
  token: localStorage.getItem("taskflow_token"),
  username: localStorage.getItem("taskflow_username") || "",
  registerMode: false,
  tasks: [],
  page: 0,
  editingTask: null,
  searchTimer: null
};

function apiUrl(path) { return `${API_BASE_URL}${path}`; }

async function apiRequest(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  if (options.body && !(options.body instanceof FormData)) headers["Content-Type"] = "application/json";
  if (state.token) headers.Authorization = `Bearer ${state.token}`;
  const response = await fetch(apiUrl(path), { ...options, headers });
  const raw = await response.text();
  let data = null;
  try { data = raw ? JSON.parse(raw) : null; } catch { data = raw; }
  if (!response.ok) {
    const detail = data && typeof data === "object" ? data.detail : null;
    throw new Error(Array.isArray(detail) ? detail.map(x => x.msg).join(", ") : (detail || `Request failed (${response.status})`));
  }
  return data;
}

function showToast(message) {
  const toast = $("toast");
  toast.textContent = message;
  toast.classList.add("show");
  setTimeout(() => toast.classList.remove("show"), 2600);
}

function setAuthMessage(message = "") { $("authMessage").textContent = message; }
function setTaskMessage(message = "") { $("taskMessage").textContent = message; }

function setRegisterMode(enabled) {
  state.registerMode = enabled;
  $("authTitle").textContent = enabled ? "Create your account" : "Sign in to your workspace";
  $("authSubtitle").textContent = enabled ? "Create an account to start organising your tasks." : "Keep your work organised and moving forward.";
  $("nameField").classList.toggle("hidden", !enabled);
  $("authEmail").required = enabled;
  $("authPassword").autocomplete = enabled ? "new-password" : "current-password";
  $("authSubmit").innerHTML = enabled ? 'Create account <span>→</span>' : 'Sign in <span>→</span>';
  $("authSwitchText").textContent = enabled ? "Already have an account?" : "New to TaskFlow?";
  $("authSwitch").textContent = enabled ? "Sign in" : "Create an account";
  setAuthMessage("");
}

function showDashboard() {
  $("authView").classList.add("hidden");
  $("dashboardView").classList.remove("hidden");
  $("profileName").textContent = state.username || "Your account";
  $("profileInitial").textContent = (state.username || "U").charAt(0).toUpperCase();
  $("welcomeName").textContent = state.username || "there";
}

function showAuth() {
  $("dashboardView").classList.add("hidden");
  $("authView").classList.remove("hidden");
  setRegisterMode(false);
}

function logout() {
  state.token = null;
  state.username = "";
  state.tasks = [];
  localStorage.removeItem("taskflow_token");
  localStorage.removeItem("taskflow_username");
  showAuth();
}

async function handleAuth(event) {
  event.preventDefault();
  setAuthMessage("");
  const username = $("authUsername").value.trim();
  const password = $("authPassword").value;
  try {
    if (state.registerMode) {
      await apiRequest("/register", {
        method: "POST",
        body: JSON.stringify({ username, email: $("authEmail").value.trim(), password })
      });
      showToast("Account created. You can now sign in.");
      setRegisterMode(false);
      $("authPassword").value = "";
      return;
    }
    const result = await apiRequest("/login", {
      method: "POST",
      body: JSON.stringify({ username, password })
    });
    state.token = result.access_token;
    state.username = username;
    localStorage.setItem("taskflow_token", state.token);
    localStorage.setItem("taskflow_username", username);
    showDashboard();
    await loadTasks();
  } catch (error) {
    setAuthMessage(error.message);
  }
}

function buildQuery() {
  const params = new URLSearchParams();
  params.set("skip", String(state.page * PAGE_SIZE));
  params.set("limit", String(PAGE_SIZE));
  if ($("statusFilter").value !== "") params.set("completed", $("statusFilter").value);
  if ($("priorityFilter").value) params.set("priority", $("priorityFilter").value);
  const search = $("searchInput").value.trim();
  if (search) params.set("search", search);
  return params.toString();
}

async function loadTasks() {
  try {
    state.tasks = await apiRequest(`/task?${buildQuery()}`);
    renderTasks();
  } catch (error) {
    if (/401|403|token|credentials/i.test(error.message)) logout();
    else showToast(error.message);
  }
}

function renderTasks() {
  const list = $("taskList");
  const tasks = state.tasks;
  const completed = tasks.filter(t => t.completed).length;
  // Counts reflect the currently loaded page because the API returns paginated results.
  $("totalCount").textContent = tasks.length;
  $("completedCount").textContent = completed;
  $("pendingCount").textContent = tasks.length - completed;
  $("completionRate").textContent = tasks.length ? `${Math.round(completed / tasks.length * 100)}%` : "0%";
  $("taskCountLabel").textContent = `${tasks.length} loaded`;
  $("pageLabel").textContent = `Page ${state.page + 1}`;
  $("prevPage").disabled = state.page === 0;
  $("prevPage").style.opacity = state.page === 0 ? ".45" : "1";
  $("nextPage").disabled = tasks.length < PAGE_SIZE;
  $("nextPage").style.opacity = tasks.length < PAGE_SIZE ? ".45" : "1";

  if (!tasks.length) {
    list.innerHTML = `<div class="empty-state"><div class="empty-icon">✧</div><strong>No tasks found</strong><span>Create a task or adjust your search and filters.</span></div>`;
    return;
  }
  list.innerHTML = tasks.map(task => {
    const priority = ["low", "medium", "high"].includes(task.priority) ? task.priority : "medium";
    const title = escapeHtml(task.title || "Untitled task");
    const description = escapeHtml(task.description || "No description");
    return `<article class="task-row ${task.completed ? "is-complete" : ""}">
      <input class="task-check" type="checkbox" data-action="toggle" data-id="${Number(task.id)}" ${task.completed ? "checked" : ""} aria-label="Mark ${title} complete">
      <div class="task-info"><div class="task-title">${title}</div><div class="task-description">${description}</div></div>
      <div class="task-meta"><span class="priority priority-${priority}">${priority}</span><span class="state ${task.completed ? "done" : ""}">${task.completed ? "Completed" : "Pending"}</span></div>
      <div class="task-actions"><button class="mini-button" data-action="edit" data-id="${Number(task.id)}">Edit</button><button class="mini-button" data-action="delete" data-id="${Number(task.id)}">Delete</button></div>
    </article>`;
  }).join("");
}

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, char => ({ "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;" }[char]));
}

function openTaskModal(task = null) {
  state.editingTask = task;
  $("modalTitle").textContent = task ? "Edit task" : "Create a task";
  $("taskTitle").value = task?.title || "";
  $("taskDescription").value = task?.description || "";
  $("taskPriority").value = task?.priority || "medium";
  $("taskCompleted").value = String(Boolean(task?.completed));
  $("saveTaskBtn").textContent = task ? "Save changes" : "Save task";
  setTaskMessage("");
  $("taskModal").classList.remove("hidden");
  $("taskTitle").focus();
}

function closeTaskModal() { $("taskModal").classList.add("hidden"); state.editingTask = null; }

async function saveTask(event) {
  event.preventDefault();
  setTaskMessage("");
  const payload = {
    title: $("taskTitle").value.trim(),
    description: $("taskDescription").value.trim(),
    priority: $("taskPriority").value,
    completed: $("taskCompleted").value === "true"
  };
  try {
    if (state.editingTask) {
      await apiRequest(`/task/${state.editingTask.id}`, { method: "PUT", body: JSON.stringify(payload) });
      showToast("Task updated.");
    } else {
      await apiRequest("/task", { method: "POST", body: JSON.stringify(payload) });
      showToast("Task created.");
    }
    closeTaskModal();
    state.page = 0;
    await loadTasks();
  } catch (error) {
    setTaskMessage(error.message);
  }
}

async function toggleTask(id, completed) {
  try {
    await apiRequest(`/task/${id}`, { method: "PATCH", body: JSON.stringify({ completed }) });
    await loadTasks();
  } catch (error) { showToast(error.message); }
}

async function deleteTask(id) {
  if (!confirm("Delete this task? This cannot be undone.")) return;
  try {
    await apiRequest(`/task/${id}`, { method: "DELETE" });
    showToast("Task deleted.");
    await loadTasks();
  } catch (error) { showToast(error.message); }
}

$("authForm").addEventListener("submit", handleAuth);
$("authSwitch").addEventListener("click", () => setRegisterMode(!state.registerMode));
$("logoutBtn").addEventListener("click", logout);
$("newTaskBtn").addEventListener("click", () => openTaskModal());
$("closeModal").addEventListener("click", closeTaskModal);
$("cancelTask").addEventListener("click", closeTaskModal);
$("taskModal").addEventListener("click", event => { if (event.target === $("taskModal")) closeTaskModal(); });
$("taskForm").addEventListener("submit", saveTask);
$("taskList").addEventListener("click", event => {
  const button = event.target.closest("button[data-action]");
  if (!button) return;
  const id = Number(button.dataset.id);
  const task = state.tasks.find(item => Number(item.id) === id);
  if (button.dataset.action === "edit" && task) openTaskModal(task);
  if (button.dataset.action === "delete") deleteTask(id);
});
$("taskList").addEventListener("change", event => {
  if (event.target.matches('input[data-action="toggle"]')) {
    toggleTask(Number(event.target.dataset.id), event.target.checked);
  }
});
$("statusFilter").addEventListener("change", () => { state.page = 0; loadTasks(); });
$("priorityFilter").addEventListener("change", () => { state.page = 0; loadTasks(); });
$("searchInput").addEventListener("input", () => {
  clearTimeout(state.searchTimer);
  state.searchTimer = setTimeout(() => { state.page = 0; loadTasks(); }, 350);
});
$("prevPage").addEventListener("click", () => { if (state.page > 0) { state.page--; loadTasks(); } });
$("nextPage").addEventListener("click", () => { if (state.tasks.length === PAGE_SIZE) { state.page++; loadTasks(); } });

if (state.token) {
  showDashboard();
  loadTasks();
} else {
  showAuth();
}
