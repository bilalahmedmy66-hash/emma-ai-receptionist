# Emma V2 Receptionist Fixes — Final

- Customer-facing `/receptionist` no longer exposes internal Calendar, Customers, Analytics, CRM, Finance, Settings or staff-management links.
- Public receptionist shows services and public team members.
- Booking can be repeated reliably in the same browser session.
- An explicit new booking request resets stale booking state.
- Customer can choose a specific staff member or `anyone`. Staff is filtered by service and live availability.
- A preferred staff member is never silently replaced by another person.
- Session chat history is tightly capped to prevent browser-cookie overflow after repeated conversations.
- Greetings, service/pricing/team/hours questions are answered locally for much faster response on low-powered PCs.
- Ollama calls have a small response budget and lightweight-model fallbacks.
