import "./styles.css";

type Profile = {
  key: string;
  title: string;
  summary: string;
  examples: string[];
  live_data_required: boolean;
};

type RunResponse = {
  selected_mode: string;
  routing: { reason: string; confidence: number };
  warnings: string[];
  final_summary: string;
};

const apiBase =
  (import.meta.env.VITE_API_BASE as string | undefined) ??
  `${window.location.protocol}//${window.location.hostname || "127.0.0.1"}:8787`;

const examples = [
  "What is the best job for a cybersecurity pentester in Germany?",
  "What is tomorrow's likely stock fall I can short?",
  "How do I implement MFA in Entra?",
  "Analyze these sign-in logs and tell me if the user is compromised.",
  "Make a nice npm web app with TypeScript and JavaScript.",
  "Create a small Android app and tell me how to build the APK."
];

const app = document.querySelector<HTMLDivElement>("#app");

if (!app) {
  throw new Error("Missing app root");
}

app.innerHTML = `
  <main class="layout">
    <section class="hero">
      <p class="eyebrow">Unified Engine Studio</p>
      <h1>Build one assistant base that can branch into many products.</h1>
      <p class="lede">Route prompts into reusable profiles, connect an OpenClaw instance, and ship a browser UI on top of the same engine.</p>
      <div class="hero-actions">
        <button id="load-catalog" class="button button-primary">Load Profiles</button>
        <button id="run-demo" class="button button-secondary">Run Example</button>
      </div>
    </section>
    <section class="panel panel-left">
      <label for="prompt" class="label">Prompt</label>
      <textarea id="prompt" class="prompt">${examples[2]}</textarea>
      <div class="chips" id="example-chips"></div>
      <button id="submit" class="button button-primary button-wide">Run Engine</button>
    </section>
    <section class="panel panel-right">
      <div class="split">
        <div>
          <h2>Profiles</h2>
          <div id="profiles" class="profiles"></div>
        </div>
        <div>
          <h2>Result</h2>
          <pre id="result" class="result">No run yet.</pre>
        </div>
      </div>
    </section>
  </main>
`;

const promptBox = document.querySelector<HTMLTextAreaElement>("#prompt");
const profilesBox = document.querySelector<HTMLDivElement>("#profiles");
const resultBox = document.querySelector<HTMLElement>("#result");
const chipsBox = document.querySelector<HTMLDivElement>("#example-chips");

for (const item of examples) {
  const button = document.createElement("button");
  button.className = "chip";
  button.textContent = item;
  button.addEventListener("click", () => {
    if (promptBox) promptBox.value = item;
  });
  chipsBox?.appendChild(button);
}

async function loadCatalog() {
  const response = await fetch(`${apiBase}/api/catalog`);
  const data: { profiles: Profile[] } = await response.json();
  if (!profilesBox) return;
  profilesBox.innerHTML = "";
  for (const profile of data.profiles) {
    const article = document.createElement("article");
    article.className = "profile-card";
    article.innerHTML = `
      <header>
        <p class="profile-kicker">${profile.key}</p>
        <h3>${profile.title}</h3>
      </header>
      <p>${profile.summary}</p>
      <p class="profile-note">${profile.live_data_required ? "Needs live validation for current facts." : "Works well with local context and static inputs."}</p>
    `;
    profilesBox.appendChild(article);
  }
}

async function runEngine() {
  if (!promptBox || !resultBox) return;
  resultBox.textContent = "Running...";
  const response = await fetch(`${apiBase}/api/run`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ input: promptBox.value })
  });
  const data: RunResponse = await response.json();
  resultBox.textContent = JSON.stringify(data, null, 2);
}

document.querySelector<HTMLButtonElement>("#load-catalog")?.addEventListener("click", () => {
  void loadCatalog();
});

document.querySelector<HTMLButtonElement>("#run-demo")?.addEventListener("click", () => {
  if (promptBox) {
    promptBox.value = examples[0];
  }
  void runEngine();
});

document.querySelector<HTMLButtonElement>("#submit")?.addEventListener("click", () => {
  void runEngine();
});

void loadCatalog();
