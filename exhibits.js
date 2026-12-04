/* Exhibits: small enhancements for the three creative exhibits.
   Each init function takes its container and is safe to skip: without
   scripting the pages keep their plain grid or stacked layouts. */

function prefersReducedMotion() {
  return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

/* Community, observed: a horizontal contact sheet.
   Native scrolling and snapping do the work; this adds keyboard moves,
   mouse drag and a progress rail. */
function initContactSheet(root) {
  var frames = Array.prototype.slice.call(root.querySelectorAll("figure"));
  if (!frames.length) return;

  root.classList.add("sheet-ready");
  root.setAttribute("role", "group");

  frames.forEach(function (frame, i) {
    frame.tabIndex = i === 0 ? 0 : -1;
    var img = frame.querySelector("img");
    if (img) img.draggable = false;
  });

  var rail = document.createElement("div");
  rail.className = "sheet-rail";
  rail.setAttribute("aria-hidden", "true");
  rail.appendChild(document.createElement("span"));
  var hint = document.createElement("p");
  hint.className = "sheet-hint";
  hint.textContent = "Drag, swipe or use the arrow keys";
  root.insertAdjacentElement("afterend", rail);
  rail.insertAdjacentElement("afterend", hint);

  function setCurrent(frame) {
    frames.forEach(function (f) { f.tabIndex = f === frame ? 0 : -1; });
  }

  function go(index) {
    var target = frames[Math.max(0, Math.min(frames.length - 1, index))];
    setCurrent(target);
    target.focus({ preventScroll: true });
    target.scrollIntoView({ behavior: prefersReducedMotion() ? "auto" : "smooth", block: "nearest", inline: "center" });
  }

  root.addEventListener("keydown", function (event) {
    var current = frames.indexOf(document.activeElement);
    if (current < 0) return;
    var next = null;
    if (event.key === "ArrowRight") next = current + 1;
    else if (event.key === "ArrowLeft") next = current - 1;
    else if (event.key === "Home") next = 0;
    else if (event.key === "End") next = frames.length - 1;
    if (next === null) return;
    event.preventDefault();
    go(next);
  });

  root.addEventListener("focusin", function (event) {
    var frame = event.target.closest ? event.target.closest("figure") : null;
    if (frame && frames.indexOf(frame) >= 0) setCurrent(frame);
  });

  var dragging = false, startX = 0, startLeft = 0, moved = false;

  root.addEventListener("pointerdown", function (event) {
    if (event.pointerType !== "mouse" || event.button !== 0) return;
    dragging = true;
    moved = false;
    startX = event.clientX;
    startLeft = root.scrollLeft;
    root.setPointerCapture(event.pointerId);
  });

  root.addEventListener("pointermove", function (event) {
    if (!dragging) return;
    var dx = event.clientX - startX;
    if (!moved && Math.abs(dx) > 4) {
      moved = true;
      root.classList.add("is-dragging");
    }
    if (moved) root.scrollLeft = startLeft - dx;
  });

  function endDrag(event) {
    if (!dragging) return;
    dragging = false;
    root.classList.remove("is-dragging");
    if (root.hasPointerCapture && root.hasPointerCapture(event.pointerId)) root.releasePointerCapture(event.pointerId);
  }
  root.addEventListener("pointerup", endDrag);
  root.addEventListener("pointercancel", endDrag);

  var ticking = false;
  function paintProgress() {
    ticking = false;
    var room = root.scrollWidth - root.clientWidth;
    var ratio = room > 0 ? root.scrollLeft / room : 0;
    rail.style.setProperty("--sheet-progress", ratio.toFixed(3));
  }
  root.addEventListener("scroll", function () {
    if (!ticking) { ticking = true; window.requestAnimationFrame(paintProgress); }
  }, { passive: true });
  paintProgress();
}

/* Made by hand: a studio wall. Each work is reachable by keyboard; its
   title, medium and year show on hover and while it holds focus. */
function initStudioWall(root) {
  var works = root.querySelectorAll("figure");
  if (!works.length) return;
  root.classList.add("wall-ready");
  Array.prototype.forEach.call(works, function (work) { work.tabIndex = 0; });
}

/* One language, many expressions: a flip-through of the brand guide
   excerpts. The five real figures stay in the page; buttons choose which
   one is showing. */
function initFlipThrough(root) {
  var pages = Array.prototype.slice.call(root.querySelectorAll(".brand-artifact"));
  if (pages.length < 2) return;

  var bar = document.createElement("div");
  bar.className = "flip-steps";
  bar.setAttribute("role", "group");
  bar.setAttribute("aria-label", "Brand guide excerpts");

  var buttons = pages.map(function (page, i) {
    var label = page.querySelector("figcaption .micro");
    var name = label ? label.textContent.split("/").pop().trim() : "Step " + (i + 1);
    var button = document.createElement("button");
    button.type = "button";
    button.textContent = name;
    button.addEventListener("click", function () { show(i); });
    bar.appendChild(button);
    return button;
  });

  function show(index) {
    pages.forEach(function (page, i) {
      if (i === index) page.setAttribute("data-current", "");
      else page.removeAttribute("data-current");
      buttons[i].setAttribute("aria-pressed", i === index ? "true" : "false");
    });
  }

  bar.addEventListener("keydown", function (event) {
    var current = buttons.indexOf(document.activeElement);
    if (current < 0) return;
    var next = null;
    if (event.key === "ArrowRight") next = (current + 1) % buttons.length;
    else if (event.key === "ArrowLeft") next = (current - 1 + buttons.length) % buttons.length;
    else if (event.key === "Home") next = 0;
    else if (event.key === "End") next = buttons.length - 1;
    if (next === null) return;
    event.preventDefault();
    show(next);
    buttons[next].focus();
  });

  root.insertAdjacentElement("beforebegin", bar);
  root.classList.add("flip-ready");
  show(0);
}

function initExhibits() {
  var sheet = document.querySelector(".photo-mosaic");
  if (sheet) initContactSheet(sheet);
  var wall = document.querySelector(".handmade-gallery");
  if (wall) initStudioWall(wall);
  var guide = document.querySelector(".brand-artifact-track");
  if (guide) initFlipThrough(guide);
}

initExhibits();
