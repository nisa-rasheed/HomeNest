
const CUSTOMER_KEYS = {
  access: "customer_access_token",
  refresh: "customer_refresh_token",
  role: "customer_role",
};

const ADMIN_KEYS = {
  access: "admin_access_token",
  refresh: "admin_refresh_token",
  role: "admin_role",
};

export const customerAuth = {
  getAccessToken: () => localStorage.getItem(CUSTOMER_KEYS.access),

  getRefreshToken: () => localStorage.getItem(CUSTOMER_KEYS.refresh),

  setTokens: (access, refresh) => {
    localStorage.setItem(CUSTOMER_KEYS.access, access);
    localStorage.setItem(CUSTOMER_KEYS.refresh, refresh);
    localStorage.setItem(CUSTOMER_KEYS.role, "customer");
  },

  clear: () => {
    localStorage.removeItem(CUSTOMER_KEYS.access);
    localStorage.removeItem(CUSTOMER_KEYS.refresh);
    localStorage.removeItem(CUSTOMER_KEYS.role);
  },

  isAuthenticated: () =>
    Boolean(localStorage.getItem(CUSTOMER_KEYS.access)),
};

export const adminAuth = {
  getAccessToken: () => localStorage.getItem(ADMIN_KEYS.access),

  getRefreshToken: () => localStorage.getItem(ADMIN_KEYS.refresh),

  setTokens: (access, refresh) => {
    localStorage.setItem(ADMIN_KEYS.access, access);
    localStorage.setItem(ADMIN_KEYS.refresh, refresh);
    localStorage.setItem(ADMIN_KEYS.role, "admin");
  },

  clear: () => {
    localStorage.removeItem(ADMIN_KEYS.access);
    localStorage.removeItem(ADMIN_KEYS.refresh);
    localStorage.removeItem(ADMIN_KEYS.role);
  },

  isAuthenticated: () =>
    Boolean(localStorage.getItem(ADMIN_KEYS.access)),
};
