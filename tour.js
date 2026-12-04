/* Guided tour: a progress rail and one "Next" button over the four stops.
   Scrolling is never intercepted. The page scrolls natively; this only reads
   which stop is under the middle of the viewport and offers a shortcut. */
function initTour(root) {
  var scope = root || document;
  var tour = scope.querySelector(".tour");
  if (!tour) return;
  var beats = Array.prototype.slice.call(tour.querySelectorAll(".tour-beat"));
  var end = tour.querySelector(".tour-end");
  if (!beats.length) return;

  var names = beats.map(function (beat) {
    var step = beat.querySelector(".tour-step");
    var text = step ? step.textContent : "";
    return text.split("/").pop().trim();
  });

  var controls = document.createElement("div");
  controls.className = "tour-controls";

  var rail = document.createElement("div");
  rail.className = "tour-rail";
  rail.setAttribute("role", "progressbar");
  rail.setAttribute("aria-label", "Tour progress");
  rail.setAttribute("aria-valuemin", "1");
  rail.setAttribute("aria-valuemax", String(beats.length));
  var fill = document.createElement("span");
  fill.className = "tour-rail-fill";
  rail.appendChild(fill);

  var next = document.createElement("button");
  next.type = "button";
  next.className = "tour-next";

  controls.appendChild(rail);
  controls.appendChild(next);
  tour.appendChild(controls);
  tour.classList.add("tour-ready");

  var current = 0;

  function show(index) {
    current = index;
    rail.setAttribute("aria-valuenow", String(index + 1));
    rail.setAttribute("aria-valuetext", "Stop " + (index + 1) + " of " + beats.length + ": " + names[index]);
    next.textContent = index + 1 < beats.length ? "Next: " + names[index + 1] : "Contact";
    beats.forEach(function (beat, i) {
      if (i === index) beat.setAttribute("data-active", "");
      else beat.removeAttribute("data-active");
    });
  }

  function update() {
    var middle = window.innerHeight / 2;
    var found = -1;
    beats.forEach(function (beat, i) {
      var box = beat.getBoundingClientRect();
      if (box.height > 0 && box.top <= middle && box.bottom > middle) found = i;
    });
    if (found >= 0) {
      show(found);
      controls.setAttribute("data-visible", "");
    } else {
      controls.removeAttribute("data-visible");
    }
  }

  function reduced() {
    return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  }

  // Where to scroll so a stop is fully readable and its links clear the fixed bar:
  // centred when it fits, otherwise its bottom edge rests just above the bar.
  function targetTop(beat) {
    var box = beat.getBoundingClientRect();
    var top = window.pageYOffset + box.top;
    var bar = controls.getBoundingClientRect();
    var clearance = window.innerHeight - bar.top + 12;
    var y = top + box.height / 2 - window.innerHeight / 2;
    var bottomLimit = top + box.height - (window.innerHeight - clearance);
    return Math.max(0, Math.max(y, bottomLimit));
  }

  next.addEventListener("click", function () {
    var behavior = reduced() ? "auto" : "smooth";
    if (current + 1 < beats.length) {
      window.scrollTo({ top: targetTop(beats[current + 1]), behavior: behavior });
    } else if (end) {
      end.scrollIntoView({ behavior: behavior, block: "start" });
    }
  });

  show(0);
  update();

  // A passive scroll listener (never prevents or redirects scrolling) keeps the
  // active stop exact; an observer band narrower than the midpoint test lagged behind.
  var queued = false;
  function schedule() {
    if (queued) return;
    queued = true;
    window.requestAnimationFrame(function () { queued = false; update(); });
  }
  window.addEventListener("scroll", schedule, { passive: true });
  window.addEventListener("resize", schedule);
}

initTour(document);
