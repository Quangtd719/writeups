(() => {
  "use strict";

  const input = document.getElementById("search-input");
  const cards = Array.from(document.querySelectorAll(".post-card[data-search]"));
  const empty = document.getElementById("empty-state");
  const list = document.getElementById("post-list");

  const normalize = (text) =>
    text
      .toLowerCase()
      .normalize("NFD")
      .replace(/[̀-ͯ]/g, "")
      .replace(/đ/g, "d");

  const applyFilter = (raw) => {
    if (!cards.length) return;
    const terms = normalize(raw).split(/\s+/).filter(Boolean);
    let shown = 0;
    for (const card of cards) {
      const haystack = normalize(card.dataset.search || "");
      const match = terms.every((term) => haystack.includes(term));
      card.hidden = !match;
      if (match) shown += 1;
    }
    if (empty) {
      empty.hidden = shown !== 0;
      if (terms.length) {
        empty.textContent = `Không có writeup nào khớp “${raw.trim()}”.`;
      } else {
        empty.textContent = "Chưa có writeup nào.";
      }
    }
    if (list) list.hidden = shown === 0 && terms.length > 0;
    document.documentElement.classList.toggle("is-filtering", terms.length > 0 && cards.length > 0);
  };

  if (input) {
    const params = new URLSearchParams(window.location.search);
    const initial = params.get("q");
    if (cards.length) {
      if (initial) {
        input.value = initial;
        applyFilter(initial);
      }
      input.addEventListener("input", () => applyFilter(input.value));

      const form = input.closest("form");
      if (form) {
        form.addEventListener("submit", (event) => {
          event.preventDefault();
          applyFilter(input.value);
          input.blur();
        });
      }
    }

    document.addEventListener("keydown", (event) => {
      const target = event.target;
      const typing =
        target instanceof HTMLElement &&
        (target.tagName === "INPUT" || target.tagName === "TEXTAREA" || target.isContentEditable);

      if (event.key === "/" && !typing && !event.metaKey && !event.ctrlKey && !event.altKey) {
        event.preventDefault();
        input.focus();
        input.select();
      } else if (event.key === "Escape" && document.activeElement === input) {
        if (input.value) {
          input.value = "";
          applyFilter("");
        } else {
          input.blur();
        }
      }
    });
  }

  // Copy buttons on code blocks
  for (const button of document.querySelectorAll(".code-copy")) {
    button.addEventListener("click", async () => {
      const block = button.closest(".codeblock");
      const code = block && block.querySelector("pre code");
      if (!code) return;
      const text = code.innerText.replace(/\n$/, "");
      try {
        if (navigator.clipboard && window.isSecureContext) {
          await navigator.clipboard.writeText(text);
        } else {
          const area = document.createElement("textarea");
          area.value = text;
          area.style.position = "fixed";
          area.style.opacity = "0";
          document.body.appendChild(area);
          area.select();
          document.execCommand("copy");
          area.remove();
        }
        const original = button.textContent;
        button.textContent = "Đã chép";
        button.classList.add("is-copied");
        window.setTimeout(() => {
          button.textContent = original;
          button.classList.remove("is-copied");
        }, 1600);
      } catch (error) {
        button.textContent = "Lỗi";
        window.setTimeout(() => {
          button.textContent = "Copy";
        }, 1600);
      }
    });
  }

  // TOC scroll-spy
  const tocLinks = Array.from(document.querySelectorAll(".toc a[href^='#']"));
  if (tocLinks.length) {
    const headings = tocLinks
      .map((link) => document.getElementById(decodeURIComponent(link.hash.slice(1))))
      .filter(Boolean);
    let ticking = false;

    const update = () => {
      ticking = false;
      let current = headings[0];
      const atBottom =
        window.innerHeight + window.scrollY >=
        document.documentElement.scrollHeight - 2;
      if (atBottom) {
        current = headings[headings.length - 1];
      } else {
        for (const heading of headings) {
          if (heading.getBoundingClientRect().top <= 110) current = heading;
          else break;
        }
      }
      for (const link of tocLinks) {
        const active =
          current && decodeURIComponent(link.hash.slice(1)) === current.id;
        link.classList.toggle("is-active", Boolean(active));
        if (active) link.setAttribute("aria-current", "true");
        else link.removeAttribute("aria-current");
      }
    };

    const onScroll = () => {
      if (!ticking) {
        ticking = true;
        window.requestAnimationFrame(update);
      }
    };

    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll);
    update();
  }
})();
