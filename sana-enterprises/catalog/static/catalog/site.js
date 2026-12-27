if ("IntersectionObserver" in window && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add("visible");
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12 });
  document.querySelectorAll(".reveal").forEach(el => observer.observe(el));
}
document.getElementById("theme")?.addEventListener("click", () => {
  document.body.classList.toggle("dark");
  localStorage.setItem("sana-theme", document.body.classList.contains("dark") ? "dark" : "light");
});
if (localStorage.getItem("sana-theme") === "dark") document.body.classList.add("dark");
const compareBox = document.getElementById("comparison");
function updateComparison() {
  if (!compareBox) return;
  compareBox.replaceChildren();
  document.querySelectorAll(".compare:checked").forEach(item => {
    const row = document.createElement("p");
    const price = item.dataset.price === "" ? NaN : Number(item.dataset.price);
    row.textContent = item.dataset.name + " · " + (Number.isFinite(price) ? "₹" + price : "Contact for price");
    if (Number.isFinite(price)) {
      const qty = document.createElement("input");
      qty.type = "number"; qty.min = "1"; qty.value = "1";
      qty.setAttribute("aria-label", "Quantity");
      const total = document.createElement("span");
      const calculate = () => total.textContent = " Estimate ₹" + (price * Math.max(1, Number(qty.value) || 1)).toFixed(2);
      qty.addEventListener("input", calculate); calculate();
      row.append(" ", qty, total);
    }
    compareBox.append(row);
  });
  if (!compareBox.children.length) compareBox.textContent = "Select a product to compare.";
}
document.querySelectorAll(".compare").forEach(el => el.addEventListener("change", updateComparison));
updateComparison();
const labels = {
  en: {catalog: "Product catalogue", products: "Products", projects: "Projects", reviews: "Reviews", enquire: "Enquire", explore: "Explore products", quote: "Request a quote"},
  hi: {catalog: "उत्पाद सूची", products: "उत्पाद", projects: "परियोजनाएँ", reviews: "समीक्षाएँ", enquire: "पूछताछ", explore: "उत्पाद देखें", quote: "कोटेशन माँगें"},
  mr: {catalog: "उत्पादन सूची", products: "उत्पादने", projects: "प्रकल्प", reviews: "अभिप्राय", enquire: "चौकशी", explore: "उत्पादने पाहा", quote: "दरपत्रक मागवा"}
};
const language = document.getElementById("language");
function translate(lang) {
  document.documentElement.lang = lang;
  document.querySelectorAll("[data-i18n]").forEach(el => {
    const value = labels[lang]?.[el.dataset.i18n];
    if (value) el.textContent = value;
  });
  localStorage.setItem("sana-language", lang);
}
if (language) {
  language.value = localStorage.getItem("sana-language") || "en";
  translate(language.value);
  language.addEventListener("change", () => translate(language.value));
}

document.querySelectorAll("[data-slide]").forEach(button => {
  button.addEventListener("click", () => {
    const track = document.getElementById(button.dataset.track);
    track?.scrollBy({left: Number(button.dataset.slide) * 310,
      behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth"});
  });
});
const bars = [...document.querySelectorAll(".bar[data-units]")];
const maxUnits = Math.max(1, ...bars.map(bar => Number(bar.dataset.units)));
bars.forEach(bar => { bar.style.width = (Number(bar.dataset.units) / maxUnits * 100) + "%"; });
