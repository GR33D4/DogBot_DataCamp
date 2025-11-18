# DogBot_DataCamp
A repo for Datacamp Challenge

**Executive Summary** 🐶✨

This notebook introduces a fully deterministic, rule-based chatbot designed to recommend dog breeds based on a user’s lifestyle and personal preferences. The objective is to provide your organization with a reliable, explainable, and easily integrable module that helps guide customers toward the breeds best suited to their environment — whether they live in an apartment, have young children, lead an active lifestyle, or require a low-noise or low-grooming companion.

The system uses a structured dataset of breed characteristics (breed_traits.csv) combined with a rule-based NLP layer that interprets natural-language answers and translates them into numerical preferences (1–5). These preferences drive a scoring engine that evaluates all breeds and produces a top-3 recommendation list ⭐, expressed as a compatibility percentage. Each recommended breed includes a short, human-readable explanation and a curated set of images fetched automatically from a GitHub dataset 📸🐕.

This approach avoids any dependency on external LLMs, ensuring full transparency, auditability, and ease of maintenance for your internal product or data teams. A hybrid mapping system — combining normalization rules and a manual correspondence table — ensures reliable matching between CSV breed names and image dataset folders.

---------------------------------------------

**Recommendations for Business Use** 🏢🚀

- Integrate this module as a recommendation engine within your website or mobile app (adoption journey, onboarding questionnaire, product selector, etc.).

- Adjust the question wording and explanations to align with your brand voice while keeping the underlying trait model intact.

- Log user responses (anonymized) to gain insights into customer behavior 📊 and refine your rule system over time.

- Have internal experts (trainers, veterinarians, advisors) validate the rule logic to ensure alignment with your operational constraints 🩺🐾.

- Wrap this engine into an internal API so it can serve multiple frontends (web, mobile, partner chatbots) while preserving a single, centralized codebase 🔧🧩.

- This notebook provides a solid foundation for deploying an interpretable, efficient, and user-friendly dog-breed recommendation system within your organization.
