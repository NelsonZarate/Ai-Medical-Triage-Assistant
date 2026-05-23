const API_BASE = `${window.location.origin}/api/v1`;

const messageList = document.getElementById("messageList");
const composerForm = document.getElementById("composerForm");
const messageInput = document.getElementById("messageInput");
const clearChatButton = document.getElementById("clearChat");
const openSignUpButton = document.getElementById("openSignUp");
const openSignInButton = document.getElementById("openSignIn");
const authModal = document.getElementById("authModal");
const closeAuthModalButton = document.getElementById("closeAuthModal");
const authForm = document.getElementById("authForm");
const signUpTab = document.getElementById("signUpTab");
const signInTab = document.getElementById("signInTab");
const nameFieldGroup = document.getElementById("nameFieldGroup");
const nameInput = document.getElementById("nameInput");
const emailInput = document.getElementById("emailInput");
const passwordInput = document.getElementById("passwordInput");
const authSubmit = document.getElementById("authSubmit");
const authFeedback = document.getElementById("authFeedback");
const sessionPill = document.getElementById("sessionPill");
const apiStatus = document.getElementById("apiStatus");
const signOutButton = document.getElementById("signOutButton");

const state = {
  conversation: JSON.parse(localStorage.getItem("medtriage_conversation")) || [],
  authMode: "signup",
  token: localStorage.getItem("medtriage_token") || "",
  email: localStorage.getItem("medtriage_email") || "",
};

function setSessionBadge() {
  sessionPill.textContent = state.email ? `Signed in: ${state.email}` : "Guest mode";
  if (state.email) {
    openSignInButton.style.display = "none";
    openSignUpButton.style.display = "none";
    signOutButton.style.display = "inline-flex";
  } else {
    openSignInButton.style.display = "inline-flex";
    openSignUpButton.style.display = "inline-flex";
    signOutButton.style.display = "none";
  }
}

function setAuthMode(mode) {
  state.authMode = mode;
  const isSignUp = mode === "signup";
  signUpTab.classList.toggle("active", isSignUp);
  signInTab.classList.toggle("active", !isSignUp);
  signUpTab.setAttribute("aria-selected", String(isSignUp));
  signInTab.setAttribute("aria-selected", String(!isSignUp));
  nameFieldGroup.classList.toggle("hidden", !isSignUp);
  authSubmit.textContent = isSignUp ? "Create account" : "Sign in";
  document.getElementById("authTitle").textContent = isSignUp ? "Create your clinic profile" : "Welcome back";
  document.getElementById("authDescription").textContent = isSignUp
    ? "Use a secure account to keep your triage sessions organized."
    : "Resume your triage sessions with your account.";
  authFeedback.textContent = "";
}

function openAuthModal(mode) {
  setAuthMode(mode);
  authModal.classList.remove("hidden");
  if (mode === "signup") {
    nameInput.focus();
  } else {
    emailInput.focus();
  }
}

function closeAuthModal() {
  authModal.classList.add("hidden");
  authFeedback.textContent = "";
}

function escapeHtml(value) {
  const escapeMap = {
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;",
  };
  return value.replace(/[&<>"']/g, (character) => escapeMap[character]);
}

function scrollMessagesToBottom() {
  messageList.scrollTop = messageList.scrollHeight;
}

function createMessageElement(role, content, extraClass = "") {
  const message = document.createElement("article");
  message.className = `message ${role} ${extraClass}`.trim();
  const meta = document.createElement("div");
  meta.className = "message-meta";
  meta.textContent = role === "user" ? "Patient" : role === "assistant" ? "Triage AI" : "System";
  const body = document.createElement("div");
  body.className = "message-content";
  body.innerHTML = typeof content === "string" ? escapeHtml(content) : "";
  message.append(meta, body);
  return { message, body };
}

function addTextMessage(role, content, extraClass = "") {
  const { message } = createMessageElement(role, content, extraClass);
  messageList.appendChild(message);
  scrollMessagesToBottom();
  return message;
}

function renderList(items) {
  const list = document.createElement("ul");
  items.forEach((item) => {
    const entry = document.createElement("li");
    entry.textContent = item;
    list.appendChild(entry);
  });
  return list;
}

function statusToClass(status) {
  if (status === "CRITICAL_EMERGENCY") {
    return "status-danger";
  }
  if (status === "AWAITING_USER_REPLY") {
    return "status-warning";
  }
  return "status-ok";
}

function buildResponseContent(data) {
  const wrapper = document.createElement("div");
  wrapper.className = "response-card";

  const badge = document.createElement("span");
  badge.className = `status-badge ${statusToClass(data.status)}`;
  badge.textContent = data.status.replaceAll("_", " ").toLowerCase();
  wrapper.appendChild(badge);

  const responseGrid = document.createElement("div");
  responseGrid.className = "response-grid";

  const summarySection = document.createElement("section");
  summarySection.className = "response-section";
  const summaryTitle = document.createElement("h3");
  summaryTitle.textContent = "Resposta";
  const summaryText = document.createElement("p");
  summaryText.textContent = data.message || data.patient_message || "A resposta foi processada com sucesso.";
  summarySection.append(summaryTitle, summaryText);
  responseGrid.appendChild(summarySection);

  if (data.status === "CRITICAL_EMERGENCY") {
    const emergencySection = document.createElement("section");
    emergencySection.className = "response-section";
    const title = document.createElement("h3");
    title.textContent = "Ação urgente";
    const text = document.createElement("p");
    text.textContent = "Os sinais descritos parecem compatíveis com uma emergência. Contacta o 112/911 de imediato.";
    emergencySection.append(title, text);
    responseGrid.appendChild(emergencySection);
  }

  if (Array.isArray(data.nurse_questions) && data.nurse_questions.length > 0) {
    const nurseSection = document.createElement("section");
    nurseSection.className = "response-section";
    const title = document.createElement("h3");
    title.textContent = "Perguntas de triagem";
    nurseSection.appendChild(title);
    nurseSection.appendChild(renderList(data.nurse_questions));
    responseGrid.appendChild(nurseSection);
  }

  if (data.triage_summary && typeof data.triage_summary === "object") {
    const summarySectionDetail = document.createElement("section");
    summarySectionDetail.className = "response-section";
    const title = document.createElement("h3");
    title.textContent = "Resumo clínico";
    const summaryList = document.createElement("ul");
    Object.entries(data.triage_summary).forEach(([key, value]) => {
      const entry = document.createElement("li");
      entry.textContent = `${key.replaceAll("_", " ")}: ${Array.isArray(value) ? value.join(", ") : value}`;
      summaryList.appendChild(entry);
    });
    summarySectionDetail.append(title, summaryList);
    responseGrid.appendChild(summarySectionDetail);
  }

  if (data.safety_check && typeof data.safety_check === "object") {
    const safetySection = document.createElement("section");
    safetySection.className = "response-section";
    const title = document.createElement("h3");
    title.textContent = "Safety check";
    const details = document.createElement("p");
    details.textContent = data.safety_check.reasoning || data.safety_check.recommended_action || "Sem detalhes adicionais.";
    safetySection.append(title, details);
    responseGrid.appendChild(safetySection);
  }

  if (data.pharmacological_safety && typeof data.pharmacological_safety === "object") {
    const medSection = document.createElement("section");
    medSection.className = "response-section";
    const title = document.createElement("h3");
    title.textContent = "Safety de medicação";
    const details = document.createElement("p");
    details.textContent = data.pharmacological_safety.patient_friendly_response || "Sem recomendações adicionais.";
    medSection.append(title, details);
    responseGrid.appendChild(medSection);
  }

  wrapper.appendChild(responseGrid);
  return wrapper;
}

function buildHistoryContext() {
  return state.conversation
    .slice(-10)
    .map((turn) => `${turn.role === "user" ? "Patient" : "Assistant"}: ${turn.content}`)
    .join("\n");
}

function setComposerBusy(isBusy) {
  messageInput.disabled = isBusy;
  composerForm.querySelector("button[type='submit']").disabled = isBusy;
}

function addConversationTurn(role, content) {
  state.conversation.push({ role, content });
  localStorage.setItem("medtriage_conversation", JSON.stringify(state.conversation));
}

async function fetchJson(url, options) {
  const response = await fetch(url, options);
  const contentType = response.headers.get("content-type") || "";
  const payload = contentType.includes("application/json") ? await response.json() : await response.text();
  if (!response.ok) {
    const message = typeof payload === "string" ? payload : payload.detail || payload.message || "Request failed";
    throw new Error(message);
  }
  return payload;
}

async function submitTriageMessage(report) {
  const body = {
    report,
    conversation_history: buildHistoryContext(),
  };

  const headers = {
    "Content-Type": "application/json",
  };

  if (state.token) {
    headers.Authorization = `Bearer ${state.token}`;
  }

  return fetchJson(`${API_BASE}/triage`, {
    method: "POST",
    headers,
    body: JSON.stringify(body),
  });
}

async function handleAuthSubmit(event) {
  event.preventDefault();
  authFeedback.textContent = "";

  const email = emailInput.value.trim();
  const password = passwordInput.value.trim();
  const name = nameInput.value.trim();

  if (!email || !password || (state.authMode === "signup" && !name)) {
    authFeedback.textContent = "Preenche os campos obrigatórios.";
    return;
  }

  authSubmit.disabled = true;
  authFeedback.textContent = "A processar...";

  try {
    const isSignUp = state.authMode === "signup";
    const endpoint = isSignUp ? "/auth/register" : "/auth/login";
    const payload = isSignUp ? { name, email, password } : { email, password };

    const data = await fetchJson(`${API_BASE}${endpoint}`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    });

    if (!isSignUp && data.access_token) {
      state.token = data.access_token;
      localStorage.setItem("medtriage_token", data.access_token);
    }

    state.email = email;
    localStorage.setItem("medtriage_email", email);
    setSessionBadge();
    authFeedback.textContent = isSignUp ? "Conta criada com sucesso." : "Sessão iniciada com sucesso.";
    setTimeout(closeAuthModal, 700);
  } catch (error) {
    authFeedback.textContent = error.message;
  } finally {
    authSubmit.disabled = false;
  }
}

async function handleComposerSubmit(event) {
  event.preventDefault();
  const report = messageInput.value.trim();
  if (!report) {
    return;
  }

  if (!state.token) {
    authFeedback.textContent = "Faz login para enviar uma mensagem para a triagem.";
    openAuthModal("login");
    return;
  }

  addConversationTurn("user", report);
  addTextMessage("user", report);
  messageInput.value = "";
  setComposerBusy(true);

  try {
    const response = await submitTriageMessage(report);
    const responseElement = document.createElement("article");
    responseElement.className = "message assistant";

    const meta = document.createElement("div");
    meta.className = "message-meta";
    meta.textContent = "Triage AI";
    responseElement.appendChild(meta);

    const body = document.createElement("div");
    body.className = "message-content";
    body.appendChild(buildResponseContent(response));
    responseElement.appendChild(body);

    messageList.appendChild(responseElement);
    scrollMessagesToBottom();

    const assistantSummary = response.patient_message || response.message || response.status;
    addConversationTurn("assistant", assistantSummary);
  } catch (error) {
    addTextMessage("system", `Erro ao comunicar com a API: ${error.message}`);
  } finally {
    setComposerBusy(false);
    messageInput.focus();
  }
}

function handlePromptClick(event) {
  const target = event.target;
  if (!(target instanceof HTMLElement)) {
    return;
  }
  const prompt = target.dataset.prompt;
  if (!prompt) {
    return;
  }
  messageInput.value = prompt;
  messageInput.focus();
}

function initializeChat() {
  messageList.innerHTML = "";
  if (state.conversation.length === 0) {
    const welcome = document.createElement("article");
    welcome.className = "message assistant";
    const meta = document.createElement("div");
    meta.className = "message-meta";
    meta.textContent = "Triage AI";
    const body = document.createElement("div");
    body.className = "message-content";
    body.textContent = "Olá. Descreve os sintomas, a duração, a intensidade e qualquer sinal de alarme. Vou devolver uma triagem clara e segura.";
    welcome.append(meta, body);
    messageList.appendChild(welcome);
  } else {
    state.conversation.forEach(turn => {
      addTextMessage(turn.role, turn.content);
    });
  }
  scrollMessagesToBottom();
}

function initializeAuth() {
  setSessionBadge();
  setAuthMode("signup");

  if (state.email) {
    state.conversation.push({ role: "system", content: `Authenticated session for ${state.email}` });
  }
}

function bindEvents() {
  composerForm.addEventListener("submit", handleComposerSubmit);
  clearChatButton.addEventListener("click", () => {
    state.conversation = [];
    localStorage.removeItem("medtriage_conversation");
    initializeChat();
  });
  document.querySelectorAll(".prompt-chip").forEach((chip) => {
    chip.addEventListener("click", handlePromptClick);
  });
  openSignUpButton.addEventListener("click", () => openAuthModal("signup"));
  openSignInButton.addEventListener("click", () => openAuthModal("login"));
  signOutButton.addEventListener("click", () => {
    state.token = "";
    state.email = "";
    localStorage.removeItem("medtriage_token");
    localStorage.removeItem("medtriage_email");
    setSessionBadge();
  });
  closeAuthModalButton.addEventListener("click", closeAuthModal);
  authModal.addEventListener("click", (event) => {
    if (event.target === authModal) {
      closeAuthModal();
    }
  });
  signUpTab.addEventListener("click", () => setAuthMode("signup"));
  signInTab.addEventListener("click", () => setAuthMode("login"));
  authForm.addEventListener("submit", handleAuthSubmit);
  messageInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      composerForm.requestSubmit();
    }
  });
}

async function pingApi() {
  try {
    const response = await fetch(`${API_BASE}/health`, { method: "GET" });
    apiStatus.textContent = response.ok ? "API online" : "API offline";
  } catch {
    apiStatus.textContent = "API offline";
  }
}

initializeChat();
initializeAuth();
bindEvents();
pingApi();
