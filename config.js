// Account sync (optional). Fill in your own Supabase project's details to turn it on; leave them empty to hide sign-in.
// Supabase dashboard -> Project Settings -> API: the Project URL and the "anon public" key.
// The anon key is designed to be public: your data is protected by the row-level security rules in supabase/schema.sql,
// not by hiding this key. Never put the "service_role" key here.
window.QG_CONFIG = {
  SUPABASE_URL: "",
  SUPABASE_ANON_KEY: "",
  // Sign-up protection (Cloudflare Turnstile). The site key is public; the secret key goes only in Supabase -> Authentication -> Attack Protection.
  CAPTCHA_SITE_KEY: ""
};
