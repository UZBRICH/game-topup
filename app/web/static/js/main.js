import { initCatalog } from "./catalog.js";
import { initCheckout } from "./checkout.js";
import { initForms } from "./forms.js";
import { initNav } from "./nav.js";
import { initOrder } from "./order.js";
import { initTelegramLogin, initAccountSession } from "./telegram-login.js";

initNav();
initCatalog();
initOrder();
initCheckout();
initForms();
initTelegramLogin();
initAccountSession();
