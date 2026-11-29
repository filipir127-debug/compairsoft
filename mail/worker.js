// Email Worker "compairsoft-mail": Cloudflare Email Routing sends contact@compairsoft.eu here, and it
// forwards each message to every inbox in FORWARD_TO (comma-separated plain-text variable set in the
// Cloudflare dashboard, not in the repository). Each inbox must be a verified routing destination.
export default {
  async email(message, env) {
    const to = (env.FORWARD_TO || "").split(",").map((s) => s.trim()).filter(Boolean);
    const results = await Promise.allSettled(to.map((a) => message.forward(a)));
    if (results.every((r) => r.status === "rejected")) message.setReject("Delivery failed");
  },
};
