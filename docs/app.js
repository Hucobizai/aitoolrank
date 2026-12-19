
const q = document.querySelector('#q');
const cat = document.querySelector('#cat');
const cards = document.querySelector('#cards');
const count = document.querySelector('#count');
const empty = document.querySelector('#empty');
let tools = [];

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function linkTo(t, label = 'Official website ↗') {
  const a = el('a', '', label);
  a.href = t.url;
  a.target = '_blank';
  a.rel = 'noopener noreferrer nofollow';
  return a;
}

// Use only explicitly approved, published affiliate destinations.
function appendAffiliateLink(parent, t) {
  if (!t.affiliate_url) return;
  const wrap = el('p', 'affiliate-link');
  const link = el('a', '', 'Affiliate link ↗');
  link.href = t.affiliate_url;
  link.target = '_blank';
  link.rel = 'sponsored nofollow noopener noreferrer';
  wrap.append(link, el('span', '', ' — we may earn a commission if you purchase through this link.'));
  parent.append(wrap);
}

function render() {
  const term = q.value.toLocaleLowerCase().trim();
  const matches = tools.filter(t =>
    (!cat.value || t.category === cat.value) &&
    [t.name, t.category, t.summary, ...(t.tags || []), ...(t.features || []), ...(t.best_for || [])]
      .join(' ').toLocaleLowerCase().includes(term)
  );
  cards.replaceChildren();
  count.textContent = `${matches.length} ${matches.length === 1 ? 'tool' : 'tools'}`;
  empty.hidden = matches.length !== 0;

  for (const t of matches) {
    const card = el('article', 'tool');
       const detailsLink = el('a', '', 'Explore tool details →');
    detailsLink.href = `tools/${encodeURIComponent(t.id)}/`;
    card.append(
      el('span', 'pill', t.category),
      el('h3', '', t.name),
      el('p', '', t.summary),
      el('div', 'price', t.pricing || 'Check vendor for pricing'),
      detailsLink,
      linkTo(t, 'Visit official website ↗')
    );
    appendAffiliateLink(card, t);
    cards.append(card);
  }
}

function populateCategories() {
  const selection = cat.value;
  const categories = [...new Set(tools.map(t => t.category))].sort((a, b) => a.localeCompare(b));
  const all = el('option', '', 'All categories');
  all.value = '';
  cat.replaceChildren(all);
  for (const category of categories) {
    const option = el('option', '', category);
    option.value = category;
    cat.append(option);
  }
  cat.value = categories.includes(selection) ? selection : '';
}

q.addEventListener('input', render);
cat.addEventListener('change', render);

// Editorial suitability metadata.
// Candidates must also exist in published tools.json.
// These are not measured performance rankings.
const profiles = {
  ollama: {
    tasks: ['local-ai', 'agent'],
    levels: ['beginner', 'intermediate', 'advanced'],
    reasons: {
      'local-ai': 'Runs supported open models locally.',
      agent: 'Can serve local models for agent projects; it is not an agent builder.'
    },
    needs: 'Local installation and suitable hardware.',
    budget: 'free'
  },
  langgraph: {
    tasks: ['agent'],
    levels: ['intermediate', 'advanced'],
    reasons: {
      agent: 'Framework for stateful, code-first agent workflows.'
    },
    needs: 'Python or JavaScript skills.',
    budget: 'free'
  },
  continue: {
    tasks: ['code'],
    levels: ['beginner', 'intermediate', 'advanced'],
    reasons: {
      code: 'Integrates AI assistance into development workflows.'
    },
    needs: 'Compatible editor and model/provider setup.',
    budget: 'variable'
  },
  aider: {
    tasks: ['code'],
    levels: ['intermediate', 'advanced'],
    reasons: {
      code: 'Terminal-first AI pair programming.'
    },
    needs: 'Terminal, Git, and compatible model/provider.',
    budget: 'variable'
  },
  comfyui: {
    tasks: ['media'],
    levels: ['intermediate', 'advanced'],
    reasons: {
      media: 'Node-based generative image and video workflows.'
    },
    needs: 'Models, workflow setup, and suitable compute.',
    budget: 'free'
  },
  cursor: {
    tasks: ['code'],
    levels: ['beginner', 'intermediate', 'advanced'],
    reasons: {
      code: 'AI-focused coding environment and agent workflows (formerly Cursor).'
    },
    needs: 'Install the editor; usage limits depend on plan.',
    budget: 'free-tier'
  },
  replit: {
    tasks: ['app'],
    levels: ['beginner', 'intermediate', 'advanced'],
    reasons: {
  app: 'Browser-based environment for creating and deploying apps.'
},
    needs: 'Account; confirm introductory access, deployment and AI usage charges.',
    budget: 'variable'
  },
  'github-copilot': {
    tasks: ['code'],
    levels: ['beginner', 'intermediate', 'advanced'],
    reasons: {
      code: 'Coding assistance within supported developer tools.'
    },
    needs: 'Supported editor or GitHub workflow; account.',
    budget: 'free-tier'
  },
  bolt: {
    tasks: ['app'],
    levels: ['beginner', 'intermediate', 'advanced'],
   reasons: {
  app: 'Builds and edits web apps from natural-language prompts.'
},
    needs: 'Account; token limits and usage-based restrictions.',
    budget: 'free-tier'
  },
  lovable: {
    tasks: ['app'],
    levels: ['beginner', 'intermediate', 'advanced'],
    reasons: {
  app: 'Prompt-driven web application creation.'
},
    needs: 'Account; free credits are limited.',
    budget: 'free-tier'
 },
  crewai: {
    tasks: ['agent'], levels: ['intermediate', 'advanced'],
    reasons: { agent: 'Framework for multi-agent workflows and automation.' },
    needs: 'Programming and compatible model/provider setup.', budget: 'free'
  },
  dify: {
    tasks: ['agent', 'app'], levels: ['beginner', 'intermediate', 'advanced'],
    reasons: { agent: 'Build AI workflows and agents.', app: 'Build AI-powered applications and workflows.' },
    needs: 'Cloud account or self-hosted setup; model fees may apply.', budget: 'free-tier'
  },
  flowise: {
    tasks: ['agent'], levels: ['intermediate', 'advanced'],
    reasons: { agent: 'Archived original project; not recommended for new work.' },
    needs: 'Legacy deployment or independently maintained fork; verify migration and security updates.', budget: 'variable'
  },
  n8n: {
    tasks: ['agent'], levels: ['intermediate', 'advanced'],
    reasons: { agent: 'Automates workflows with integrations and AI components.' },
    needs: 'Self-hosted or managed setup; hosting and model costs may apply.', budget: 'free'
  },
  runway: {
    tasks: ['media'], levels: ['beginner', 'intermediate', 'advanced'],
    reasons: { media: 'Generates and edits creative video.' },
    needs: 'Account; video generation uses credits.', budget: 'free-tier'
  },
  pika: {
    tasks: ['media'], levels: ['beginner', 'intermediate', 'advanced'],
    reasons: { media: 'AI video creation and editing.' },
    needs: 'Account; verify current credit and plan requirements.', budget: 'free-tier'
  },
  kling: {
    tasks: ['media'], levels: ['beginner', 'intermediate', 'advanced'],
    reasons: { media: 'Creates videos from text and image prompts.' },
    needs: 'Account; access and credit limits can change.', budget: 'variable'
  },
  luma: {
    tasks: ['media'], levels: ['beginner', 'intermediate', 'advanced'],
    reasons: { media: 'Generates and edits creative images and videos.' },
    needs: 'Account; access and usage limits can change.', budget: 'free-tier'
  },
  heygen: {
    tasks: ['media'], levels: ['beginner', 'intermediate', 'advanced'],
    reasons: { media: 'Creates talking-avatar videos and presentations.' },
    needs: 'Account; video and credit limits may apply.', budget: 'free-tier'
  },
  synthesia: {
    tasks: ['media'], levels: ['beginner', 'intermediate', 'advanced'],
    reasons: { media: 'Creates avatar-based training and educational videos.' },
    needs: 'Account; verify monthly allowance and commercial terms.', budget: 'free-tier'
  },
  elevenlabs: {
    tasks: ['audio'], levels: ['beginner', 'intermediate', 'advanced'],
    reasons: { audio: 'Generates speech and supports audio and dubbing workflows.' },
    needs: 'Account; usage limits and rights depend on the plan.', budget: 'free-tier'
  },
  suno: {
    tasks: ['audio'], levels: ['beginner', 'intermediate', 'advanced'],
    reasons: { audio: 'Generates and edits music from prompts.' },
    needs: 'Account; the free tier does not include commercial-use rights in the catalog record.', budget: 'free-tier'
  },
  perplexity: {
    tasks: ['research'], levels: ['beginner', 'intermediate', 'advanced'],
    reasons: { research: 'Answers research questions with sourced web results.' },
    needs: 'Account may be needed for advanced features; verify sources.', budget: 'free-tier'
  },
  notebooklm: {
    tasks: ["documents", 'research', 'writing'], levels: ['beginner', 'intermediate', 'advanced'],
    reasons: { documents: 'Ask questions using a defined set of source documents.', research: 'Explores and summarizes information from supplied sources.', writing: 'Organizes source material and helps summarize it.' },
    needs: 'Account and source documents; limits vary.', budget: 'free-tier'
  },
  chatgpt: {
    tasks: ["documents", 'writing', 'research', 'code'], levels: ['beginner', 'intermediate', 'advanced'],
    reasons: { documents: 'Compare attached files and draft a checked comparison.', writing: 'Conversational help with drafting, editing, and brainstorming.', research: 'Helps analyze sources and answer questions; check citations.', code: 'Helps write, explain, and debug code.' },
    needs: 'Usage limits and feature access depend on the plan.', budget: 'free-tier'
  },
  claude: {
    tasks: ["documents", 'writing', 'research', 'code'], levels: ['beginner', 'intermediate', 'advanced'],
    reasons: { documents: 'Analyze and compare uploaded document content.', writing: 'Conversational assistance for drafting and analysis.', research: 'Supports information analysis; check sources and results.', code: 'Helps with programming and reasoning about code.' },
    needs: 'Usage limits and feature access depend on the plan.', budget: 'free-tier'
  },
  gemini: {
    tasks: ['writing', 'research', 'code'], levels: ['beginner', 'intermediate', 'advanced'],
    reasons: { writing: 'Conversational assistance for drafting and brainstorming.', research: 'Supports research and information analysis; verify answers.', code: 'Helps with software-development questions and code.' },
    needs: 'Usage limits and feature access depend on the plan.', budget: 'free-tier'
  },
  "zapier": {
    "tasks": [
      "agent"
    ],
    "levels": [
      "beginner",
      "intermediate",
      "advanced"
    ],
    "reasons": {
      "agent": "Connect business apps and automate repeatable tasks without code."
    },
    "needs": "Account and connected app permissions; task limits apply.",
    "budget": "free-tier"
  },
  "make": {
    "tasks": [
      "agent"
    ],
    "levels": [
      "beginner",
      "intermediate",
      "advanced"
    ],
    "reasons": {
      "agent": "Visual builder for app integrations, branching workflows and AI-powered automation."
    },
    "needs": "Account and connected services; credits and model costs may apply.",
    "budget": "free-tier"
  },
  "pipedream": {
    "tasks": [
      "agent"
    ],
    "levels": [
      "intermediate",
      "advanced"
    ],
    "reasons": {
      "agent": "Connect APIs and automate workflows with prebuilt integrations and custom code."
    },
    "needs": "Account, API permissions and basic programming; execution limits apply.",
    "budget": "free-tier"
  },
  "botpress": {
    "tasks": [
      "agent"
    ],
    "levels": [
      "beginner",
      "intermediate",
      "advanced"
    ],
    "reasons": {
      "agent": "Build conversational AI agents for support and other customer-facing workflows."
    },
    "needs": "Account, approved knowledge sources and monitored conversations.",
    "budget": "free-tier"
  },
  "langflow": {
    "tasks": [
      "agent"
    ],
    "levels": [
      "intermediate",
      "advanced"
    ],
    "reasons": {
      "agent": "Open-source visual environment for building language-model workflows and agents."
    },
    "needs": "Local or hosted setup and compatible model providers.",
    "budget": "free"
  },
  "windsurf": {
    "tasks": [
      "code"
    ],
    "levels": [
      "beginner",
      "intermediate",
      "advanced"
    ],
    "reasons": {
      "code": "AI-assisted development environment that evolved from the Windsurf editor."
    },
    "needs": "Compatible computer and editor installation; check current plan and branding.",
    "budget": "free-tier"
  },
  "v0": {
    "tasks": [
      "app"
    ],
    "levels": [
      "beginner",
      "intermediate",
      "advanced"
    ],
    "reasons": {
      "app": "Generate and refine web applications and interfaces from prompts."
    },
    "needs": "Account; verify credit usage and hosting requirements.",
    "budget": "free-tier"
  },
  "cline": {
    "tasks": [
      "code"
    ],
    "levels": [
      "intermediate",
      "advanced"
    ],
    "reasons": {
      "code": "Open-source coding agent with flexible model-provider selection."
    },
    "needs": "Supported editor or terminal, model configuration and potential inference charges.",
    "budget": "variable"
  },
  "claude-code": {
    "tasks": [
      "code"
    ],
    "levels": [
      "intermediate",
      "advanced"
    ],
    "reasons": {
      "code": "AI coding agent for repository-aware development tasks."
    },
    "needs": "Compatible environment and eligible plan or API access.",
    "budget": "variable"
  },
  "codex": {
    "tasks": [
      "code"
    ],
    "levels": [
      "beginner",
      "intermediate",
      "advanced"
    ],
    "reasons": {
      "code": "AI software engineering agent for implementing, reviewing and testing code."
    },
    "needs": "Eligible ChatGPT plan or trial, repository access and a supported coding environment.",
    "budget": "variable"
  },
  "firefly": {
    "tasks": [
      "media"
    ],
    "levels": [
      "beginner",
      "intermediate",
      "advanced"
    ],
    "reasons": {
      "media": "Generative creative tools for images, video and other media."
    },
    "needs": "Adobe account; generation credits and model restrictions apply.",
    "budget": "free-tier"
  },
  "capcut": {
    "tasks": [
      "media"
    ],
    "levels": [
      "beginner",
      "intermediate",
      "advanced"
    ],
    "reasons": {
      "media": "Video editor with AI-assisted editing, captions and generative tools."
    },
    "needs": "Supported app or browser; feature availability varies.",
    "budget": "free-tier"
  },
  "opusclip": {
    "tasks": [
      "media"
    ],
    "levels": [
      "beginner",
      "intermediate",
      "advanced"
    ],
    "reasons": {
      "media": "Repurpose longer videos into shorter, captioned clips."
    },
    "needs": "Source video and account; verify export limits.",
    "budget": "free-tier"
  },
  "descript": {
    "tasks": [
      "media",
      "audio",
      "transcription"
    ],
    "levels": [
      "beginner",
      "intermediate",
      "advanced"
    ],
    "reasons": {
      "media": "Edit recorded video and audio through a text-based editing workflow.",
      "audio": "Edit recorded video and audio through a text-based editing workflow.",
      "transcription": "Edit the transcript alongside the recorded media."
    },
    "needs": "Account and source recordings; media hours and AI credits apply.",
    "budget": "free-tier"
  },
  "canva": {
    "tasks": [
      "media"
    ],
    "levels": [
      "beginner",
      "intermediate",
      "advanced"
    ],
    "reasons": {
      "media": "AI-assisted design and video tools for assembling branded creative assets."
    },
    "needs": "Canva account and source media; limits differ across features.",
    "budget": "free-tier"
  },
  "murf": {
    "tasks": [
      "audio"
    ],
    "levels": [
      "beginner",
      "intermediate",
      "advanced"
    ],
    "reasons": {
      "audio": "Produce scripted voiceovers using synthetic voices in a browser-based studio."
    },
    "needs": "Account; paid download access and plan rights must be checked.",
    "budget": "variable"
  },
  "adobe-podcast": {
    "tasks": [
      "audio"
    ],
    "levels": [
      "beginner",
      "intermediate",
      "advanced"
    ],
    "reasons": {
      "audio": "Browser-based tools for improving spoken-word recordings and producing audio."
    },
    "needs": "Supported audio file or microphone and account; check upload limits.",
    "budget": "free-tier"
  },
  "speechify-studio": {
    "tasks": [
      "audio"
    ],
    "levels": [
      "beginner",
      "intermediate",
      "advanced"
    ],
    "reasons": {
      "audio": "Create voiceovers and dubbing for projects using synthetic speech."
    },
    "needs": "Studio account; verify rights for the intended publication.",
    "budget": "free-tier"
  },
  "elicit": {
    "tasks": [
      "research",
      "literature"
    ],
    "levels": [
      "beginner",
      "intermediate",
      "advanced"
    ],
    "reasons": {
      "literature": "Find academic papers and organize research evidence.",
      "research": "Search academic literature and organize evidence for research questions."
    },
    "needs": "Account and relevant source access; research allowances vary.",
    "budget": "free-tier"
  },
  "consensus": {
    "tasks": [
      "research",
      "literature"
    ],
    "levels": [
      "beginner",
      "intermediate",
      "advanced"
    ],
    "reasons": {
      "literature": "Explore research publications aligned with a scientific question.",
      "research": "Search scientific publications and explore evidence-based answers."
    },
    "needs": "Account for some features; verify study quality and full-text access.",
    "budget": "free-tier"
  },
  "scispace": {
    "tasks": [
      "research",
      "literature"
    ],
    "levels": [
      "beginner",
      "intermediate",
      "advanced"
    ],
    "reasons": {
      "literature": "Discover and read scientific papers with AI assistance.",
      "research": "AI-assisted workflows for reading scientific articles and exploring literature."
    },
    "needs": "Account and access to relevant papers; confirm plan limits.",
    "budget": "variable"
  },
  "microsoft-copilot": {
    "tasks": [
      "writing",
      "research"
    ],
    "levels": [
      "beginner",
      "intermediate",
      "advanced"
    ],
    "reasons": {
      "writing": "General-purpose AI assistant for drafting, questions and web-supported exploration.",
      "research": "General-purpose AI assistant for drafting, questions and web-supported exploration."
    },
    "needs": "Account or supported access; product and organization settings vary.",
    "budget": "free-tier"
  },
  "notion-ai": {
    "tasks": [
      "writing",
      "research"
    ],
    "levels": [
      "beginner",
      "intermediate",
      "advanced"
    ],
    "reasons": {
      "writing": "AI assistance within the Notion workspace for working with notes and team knowledge.",
      "research": "AI assistance within the Notion workspace for working with notes and team knowledge."
    },
    "needs": "Notion workspace; confirm AI entitlement, permissions and data controls.",
    "budget": "variable"
  },
  otter: {
    tasks: ['meetings', 'transcription'], levels: ['beginner', 'intermediate', 'advanced'],
    reasons: {meetings: 'Capture calls as searchable transcripts.', transcription: 'Review spoken recordings with speaker labels.'},
    needs: 'Account, compatible capture method and permission to record; plan limits apply.', budget: 'free-tier'
  },
  fathom: {
    tasks: ['meetings'], levels: ['beginner', 'intermediate', 'advanced'],
    reasons: {meetings: 'Capture supported online meetings for post-call review.'},
    needs: 'Supported meeting platform and participant permission; verify team features.', budget: 'free-tier'
  },
  fireflies: {
    tasks: ['meetings', 'transcription'], levels: ['beginner', 'intermediate', 'advanced'],
    reasons: {meetings: 'Review a searchable archive of permitted calls.', transcription: 'Transcribe supported uploaded recordings.'},
    needs: 'Account; free allowances and sharing settings vary.', budget: 'free-tier'
  },
  krisp: {
    tasks: ['meetings'], levels: ['beginner', 'intermediate', 'advanced'],
    reasons: {meetings: 'Combine call noise reduction with meeting notes.'},
    needs: 'Compatible app and audio setup; trial is time-limited.', budget: 'variable'
  },
  whisper: {
    tasks: ['transcription'], levels: ['intermediate', 'advanced'],
    reasons: {transcription: 'Run open speech recognition models on local hardware.'},
    needs: 'Python, ffmpeg, compatible hardware and model download.', budget: 'free'
  },
  'semantic-scholar': {
    tasks: ['research', 'literature'], levels: ['beginner', 'intermediate', 'advanced'],
    reasons: {research: 'Discover academic papers and related work.', literature: 'Search academic publications and follow citation connections.'},
    needs: 'Public search; obtain authorized full-text access when needed.', budget: 'free'
  },
  researchrabbit: {
    tasks: ['research', 'literature'], levels: ['beginner', 'intermediate', 'advanced'],
    reasons: {research: 'Explore a reading list around known papers.', literature: 'Discover connected work from a small seed set.'},
    needs: 'Account; core search is free with optional premium controls.', budget: 'free-tier'
  },
  litmaps: {
    tasks: ['research', 'literature'], levels: ['beginner', 'intermediate', 'advanced'],
    reasons: {research: 'Track connections between papers and research updates.', literature: 'Explore a visual citation network and monitor a topic.'},
    needs: 'Account; free map and search limits apply.', budget: 'free-tier'
  },
  scite: {
    tasks: ['research', 'literature'], levels: ['beginner', 'intermediate', 'advanced'],
    reasons: {research: 'Investigate the context of scientific citation claims.', literature: 'Examine how later papers discuss a finding.'},
    needs: 'Check institutional access or current trial and subscription conditions.', budget: 'variable'
  }
};

const taskNames = {
  'local-ai': 'local AI',
  agent: 'AI agents',
  code: 'coding assistance',
app: 'website and app building',
  media: 'generative media',
  writing: 'writing and brainstorming',
  research: 'research and source analysis',
  audio: 'audio and music',
  meetings: 'meeting notes',
  transcription: 'audio transcription',
  literature: 'academic literature discovery',
  documents: 'document comparison'
};

function renderFinder() {
  const task = document.querySelector('#task').value;
  const level = document.querySelector('#level').value;
  const budget = document.querySelector('#budget').value;
  const out = document.querySelector('#recommendations');
  out.replaceChildren();

  const matches = tools
    .map(t => ({ tool: t, profile: profiles[t.id] }))
    .filter(x =>
      x.tool.lifecycle !== 'archived' &&
      x.profile &&
      x.profile.tasks.includes(task) &&
      x.profile.levels.includes(level)
    );

  // Free means a documented no-cost entry point,
  // not guaranteed zero total cost.

const eligible = (budget === 'free'
  ? matches.filter(x =>
      ['free', 'free-tier'].includes(x.profile.budget)
    )
  : matches
).sort((a, b) => {
  if (task === 'agent') {
    const priority = {
      langgraph: 0,
      dify: 1,
      crewai: 2,
      n8n: 4,
      ollama: 9
    };
    return (priority[a.tool.id] ?? 99) -
           (priority[b.tool.id] ?? 99);
  }
  return 0;
});

  if (!eligible.length) {
    out.append(el(
      'p',
      'muted',
      `No verified ${level}-friendly match in our current catalog for ${taskNames[task] || 'this task'} under the selected budget.`
    ));

    if (matches.length && budget === 'free') {
      out.append(el(
        'p',
        'muted',
        'Some relevant tools have variable model/provider costs. Try a different budget setting.'
      ));
    } else {
      out.append(el(
        'p',
        'muted',
        'Try Intermediate or a different task to explore other options.'
      ));
    }
    return;
  }

  // Editorial order, not a performance score.
  eligible.forEach((x, i) => {
    const t = x.tool;
    const p = x.profile;
    const box = el('article', 'match');

    box.append(
      el('span', 'pill', i === 0
        ? 'Suggested starting point'
        : 'Also relevant'),
      el('h3', '', t.name),
      el('p', '', p.reasons[task]),
      el('p', 'muted', 'Requirements: ' + p.needs)
    );

    if (budget === 'free') {
      box.append(el(
        'p',
        'muted',
        'Recorded pricing (verify current free entry point): ' +
        (t.pricing || 'Verify vendor pricing').replace(/[.!?]+$/, '') +
        '. Limits, model fees, and hardware costs may apply.'
      ));
    } else {
      box.append(el(
        'p',
        'muted',
        'Recorded pricing: ' + (t.pricing || 'Verify vendor pricing').replace(/[.!?]+$/, '') + '. Verify current prices with the provider.'
      ));
    }

    box.append(linkTo(t));
    appendAffiliateLink(box, t);
    out.append(box);
  });
}

function populateComparison() {
  const a = document.querySelector('#compare-a');
  const b = document.querySelector('#compare-b');

  for (const sel of [a, b]) {
    sel.replaceChildren();

    tools.forEach(t => {
      const o = document.createElement('option');
      o.value = t.id;
      o.textContent = t.name;
      sel.append(o);
    });
  }

  if (tools.length > 1) b.selectedIndex = 1;
  renderComparison();
}

function renderComparison() {
  const out = document.querySelector('#comparison');
  out.replaceChildren();

  const a = tools.find(t =>
    t.id === document.querySelector('#compare-a').value
  );
  const b = tools.find(t =>
    t.id === document.querySelector('#compare-b').value
  );

  if (!a || !b) return;

  if (a.id === b.id) {
    out.append(el(
      'p',
      'muted',
      'Choose two different tools to compare.'
    ));
    return;
  }

  const pairs = {
    'langgraph|ollama':
      'These tools complement each other: LangGraph orchestrates agent workflows, while Ollama can provide locally served models.',
    'aider|continue':
      'Both help with coding. Continue is designed around editor workflows; Aider focuses on terminal-based pair programming.',
    "make|zapier": "Both connect business apps. Make emphasizes visual, branching workflows; Zapier focuses on automating actions across connected services. Compare the task or credit cost of your actual workflow.",
    "lovable|v0": "Both help generate web apps from prompts. Compare the generated code, design refinement, export path and deployment requirements on the same prototype.",
    "claude-code|codex": "Both are repository-focused coding agents. Test the same scoped change and compare review effort, permissions, test results and plan limits.",
    "consensus|elicit": "Both explore academic literature. Consensus is oriented toward finding research evidence for questions; Elicit supports organizing and extracting evidence across papers. Verify primary studies.",
    "descript|opusclip": "Descript helps edit a recording through its transcript; OpusClip focuses on extracting short clips from longer videos. Compare the output on the same recording.",
    "elevenlabs|murf": "Both offer synthetic speech. Compare pronunciation on a sample script, editing control, download access and rights for the intended publication."
  };

  const key = [a.id, b.id].sort().join('|');

  out.append(el(
    'p',
    'comparison-insight',
    pairs[key] ||
    'Compare the tools’ stated purposes, pricing, and setup requirements; no performance winner is claimed.'
  ));

  for (const t of [a, b]) {
    const card = el('article', 'match');
    const p = profiles[t.id];

    card.append(
      el('h3', '', t.name),
      el('p', '', t.summary),
      el('p', 'muted', 'Category: ' + t.category),
      el('p', 'muted', 'Cost notes: ' +
        (t.pricing || 'Verify with vendor')),
      el('p', 'muted', 'Setup: ' +
        (p?.needs || 'Check official documentation')),
      el('p', 'muted', 'Tags: ' + (t.tags || []).join(', ')),
      el('p', 'muted', 'Editorial information updated: ' + (t.editorial_reviewed || t.verified || 'Not recorded')),
      linkTo(t, 'Official source ↗')
    );
    appendAffiliateLink(card, t);

    out.append(card);
  }
}

['task', 'level', 'budget'].forEach(id =>
  document.getElementById(id).addEventListener(
    'change', renderFinder
  )
);

['compare-a', 'compare-b'].forEach(id =>
  document.getElementById(id).addEventListener(
    'change', renderComparison
  )
);

// The generated homepage embeds a content-derived version of this script and catalog.
const assetVersion = document.currentScript?.src?.split('?v=')[1];
const catalogUrl = assetVersion ? 'tools.json?v=' + encodeURIComponent(assetVersion) : 'tools.json';
fetch(catalogUrl, { cache: 'no-cache' })
  .then(r => {
    if (!r.ok) throw Error('Failed to load tool database');
    return r.json();
  })
  .then(data => {
    if (!Array.isArray(data)) throw Error('Invalid tool database');
    tools = data.filter(t => t.status === 'approved');
    populateCategories();
    render();
    populateComparison();
    renderFinder();
  })
  .catch(() => {
    count.textContent = 'Unavailable';
    empty.hidden = false;
    empty.textContent =
      'Unable to load the tool directory. Refresh the page to try again.';
  });
