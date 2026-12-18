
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
      code: 'AI-focused code editor with chat and agent features.'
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
    reasons: { agent: 'Visual builder for language-model applications and agent workflows.' },
    needs: 'Self-hosted or managed setup and model/provider access.', budget: 'free'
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
    tasks: ['research', 'writing'], levels: ['beginner', 'intermediate', 'advanced'],
    reasons: { research: 'Explores and summarizes information from supplied sources.', writing: 'Organizes source material and helps summarize it.' },
    needs: 'Account and source documents; limits vary.', budget: 'free-tier'
  },
  chatgpt: {
    tasks: ['writing', 'research', 'code'], levels: ['beginner', 'intermediate', 'advanced'],
    reasons: { writing: 'Conversational help with drafting, editing, and brainstorming.', research: 'Helps analyze sources and answer questions; check citations.', code: 'Helps write, explain, and debug code.' },
    needs: 'Usage limits and feature access depend on the plan.', budget: 'free-tier'
  },
  claude: {
    tasks: ['writing', 'research', 'code'], levels: ['beginner', 'intermediate', 'advanced'],
    reasons: { writing: 'Conversational assistance for drafting and analysis.', research: 'Supports information analysis; check sources and results.', code: 'Helps with programming and reasoning about code.' },
    needs: 'Usage limits and feature access depend on the plan.', budget: 'free-tier'
  },
  gemini: {
    tasks: ['writing', 'research', 'code'], levels: ['beginner', 'intermediate', 'advanced'],
    reasons: { writing: 'Conversational assistance for drafting and brainstorming.', research: 'Supports research and information analysis; verify answers.', code: 'Helps with software-development questions and code.' },
    needs: 'Usage limits and feature access depend on the plan.', budget: 'free-tier'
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
  audio: 'audio and music'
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
      flowise: 3,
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
        (t.pricing || 'Verify vendor pricing') +
        '. Limits, model fees, and hardware costs may apply.'
      ));
    } else {
      box.append(el(
        'p',
        'muted',
        'Recorded pricing: ' + (t.pricing || 'Verify vendor pricing') + '. Verify current prices with the provider.'
      ));
    }

    box.append(linkTo(t));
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
      'Both help with coding. Continue is designed around editor workflows; Aider focuses on terminal-based pair programming.'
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

fetch('tools.json')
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
