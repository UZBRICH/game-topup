import { initCatalog } from "./catalog.js";
import { initCheckout } from "./checkout.js";
import { initForms } from "./forms.js";
import { initNav } from "./nav.js";
import { initOrder } from "./order.js";
import { initTelegramLogin } from "./telegram-login.js";
import { initAccountArea } from "./account.js";
import { initAdminDashboard } from "./admin.js";

initNav();
initCatalog();
initOrder();
initCheckout();
initForms();
initTelegramLogin();
initAccountArea();
initAdminDashboard();
