import { api, ContractNotAvailable } from "./api.js";

export function setError(input, message) {
  const error = document.getElementById(`${input.id}-error`);
  if (!error) return;
  error.textContent = message;
  error.hidden = false;
  input.setAttribute("aria-invalid", "true");
  const ids = new Set((input.getAttribute("aria-describedby") ?? "").split(" ").filter(Boolean));
  ids.add(error.id);
  input.setAttribute("aria-describedby", [...ids].join(" "));
}

export function clearError(input) {
  const error = document.getElementById(`${input.id}-error`);
  if (error) {
    error.textContent = "";
    error.hidden = true;
  }
  input.removeAttribute("aria-invalid");
}

const fieldsOf = (form) => [...form.querySelectorAll("[data-field] input, [data-field] textarea")];

function messageFor(input, form) {
  const value = input.value.trim();
  const text = form.dataset;
  if (input.required && !value) return text.msgRequired;
  if (input.type === "email" && value && !input.checkValidity()) return text.msgEmail;
  if (input.minLength > 0 && value && input.value.length < input.minLength) return text.msgPasswordShort;
  if (input.dataset.match) {
    const other = form.querySelector(input.dataset.match);
    if (other && other.value !== input.value) return text.msgMismatch;
  }
  return "";
}

/** Validates every field, shows messages, and returns the invalid inputs (empty when valid). */
export function validateForm(form) {
  const inputs = fieldsOf(form);
  const invalid = [];
  for (const input of inputs) {
    clearError(input);
    if (input.type !== "password") input.value = input.value.trim();
    const message = messageFor(input, form);
    if (message) {
      setError(input, message);
      invalid.push(input);
    }
  }
  // "At least one of" groups, e.g. phone or email at checkout.
  const groups = new Set(inputs.map((input) => input.dataset.group).filter(Boolean));
  for (const group of groups) {
    const members = inputs.filter((input) => input.dataset.group === group);
    if (members.every((input) => !input.value.trim())) {
      setError(members[0], form.dataset.msgContact);
      invalid.push(members[0]);
    }
  }
  return invalid;
}

/** Generic forms (tracking, sign in, register, support): validate, then call the api layer. */
export function initForms() {
  for (const form of document.querySelectorAll("[data-form]")) {
    for (const input of fieldsOf(form)) input.addEventListener("input", () => clearError(input));
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      const status = form.querySelector("[data-status]");
      if (status) status.hidden = true;
      const invalid = validateForm(form);
      if (invalid.length) {
        invalid[0].focus();
        return;
      }
      try {
        const result = await api[form.dataset.action](Object.fromEntries(new FormData(form)));
        if (form.dataset.action === "trackOrder" && status) {
          status.querySelector("[data-status-title]").textContent = form.dataset.msgSuccess;
          status.querySelector("[data-status-message]").textContent =
            `${result.game} — ${result.package}. ${result.order_number}: ${result.status}.`;
          status.hidden = false;
        }
      } catch (error) {
        if (status) {
          const title = status.querySelector("[data-status-title]");
          const message = status.querySelector("[data-status-message]");
          if (title) title.textContent = form.dataset.msgError || "";
          if (message) {
            message.textContent = error instanceof ContractNotAvailable
              ? error.message
              : (error.message || form.dataset.msgError || "");
          }
          status.hidden = false;
        } else if (!(error instanceof ContractNotAvailable)) {
          throw error;
        }
      }
    });
  }
}
