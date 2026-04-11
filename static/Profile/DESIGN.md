# Design System Specification

## 1. Overview & Creative North Star
The Creative North Star for this design system is **"Tactile Neo-Memphis."** 

This system rejects the sterile, flat "SaaS-standard" look in favor of a physical, editorial-inspired environment. It is designed to feel like a high-end physical scrapbook or a bespoke zine—intentional, energetic, and deeply tactile. We move beyond the grid by using primitive geometric shapes as structural anchors, creating an asymmetrical rhythm that feels alive. 

The juxtaposition of the creamy `#FFFDF5` background with the aggressive "Pop" of the chunky borders and offset shadows creates a premium tension: it is both high-fashion and school-yard friendly.

## 2. Colors & Surface Logic

### The Palette
The color logic is built on high-contrast vibrance against a sophisticated neutral base.
- **Primary (`#8B5CF6`):** The "Intelligence" color. Used for primary actions and core branding.
- **Secondary (`#F472B6`):** The "Energy" color. Used for social interactions and notifications.
- **Tertiary (`#FBBF24`):** The "Highlight" color. Used for attention-grabbing accents and achievements.
- **Quaternary (`#34D399`):** The "Growth" color. Used for success states and creative tools.

### The "No-Line" Rule
Standard 1px borders are strictly prohibited for sectioning or layout. To define boundaries, designers must use one of two methods:
1.  **Background Shifts:** Distinguish sections by moving between `surface` (#FFFDF5) and `surface-container-low` (#ECF1FF).
2.  **Chunky Definition:** If a boundary is required, it must be the **2px `on_background` border**. There is no middle ground; the UI is either seamlessly blended or boldly defined.

### Surface Hierarchy & Nesting
Treat the UI as a series of physical layers. Use the `surface-container` tiers to create depth without relying on color alone:
- **Surface (Base):** Your canvas.
- **Surface-Container-Low:** For large structural areas (sidebars, secondary feeds).
- **Surface-Container-Highest:** For floating elements or active states.

### Signature Textures & Glass
To elevate the "Pop" vibe into a high-end experience:
- **The Glass Rule:** Modals and floating navigation should use semi-transparent versions of `surface` with a 12px backdrop blur. This prevents the "pasted-on" look of traditional web apps.
- **Vibrant Gradients:** For Hero CTAs, use a subtle linear gradient from `primary` (#8B5CF6) to `primary_container` (#AE8DFF). This adds a "soul" and depth that prevents the flat colors from feeling juvenile.

## 3. Typography
The typography system relies on a high-contrast scale jump to maintain an editorial feel.

- **Display & Headlines (Outfit):** Set in Bold or ExtraBold. The geometric nature of Outfit mimics the "primitive shapes" of the visual system. Use `tight` letter-spacing (-0.02em) for large headlines to create a "blocky" feel.
- **Body & UI (Plus Jakarta Sans):** Selected for its exceptional legibility and modern, friendly curves. It balances the aggression of the headers with a professional, breathable feel.
- **Editorial Hierarchy:** Always lead with a `display-lg` element when possible. Avoid "even" sizing; if you have a Title and a Body, make the Title significantly larger and heavier than you think is necessary.

## 4. Elevation & Depth

### The Layering Principle
Depth is achieved through **Tonal Layering**. Instead of using shadows to create lift on every card, place a `surface-container-lowest` (#FFFFFF) card on a `surface-container-low` (#ECF1FF) background. This creates a soft, natural "lift" that feels premium.

### Hard Offset Shadows
While structural layering is tonal, **Interactive Elevation** uses the signature Hard Offset Shadow:
- **Shadow Token:** `4px 4px 0px 0px #1E293B` (Small) or `8px 8px 0px 0px #1E293B` (Large).
- These are not "shadows" in the traditional sense; they are "extruded foundations." They should only be applied to buttons, cards, and input fields to signal "press-ability."

### The "Ghost Border" Fallback
In rare cases where a container needs definition but a chunky 2px border is too loud, use a **Ghost Border**: The `outline-variant` token at 15% opacity. This provides just enough friction for the eye without breaking the "No-Line" rule.

## 5. Components

### Buttons
- **Primary:** `primary` background, `on_primary` text, 2px border, 4px hard offset shadow.
- **Interaction:** On hover, the shadow disappears, and the button translates 2px down and 2px right (mimicking a physical "click").
- **Shape:** Use the `md` (0.75rem) roundedness scale.

### Cards & Lists
- **No Dividers:** Lists must never use horizontal lines. Use 16px or 24px of vertical white space to separate items.
- **Nesting:** A card sitting on a `surface` should have a `surface-container-highest` background to create a "punched-out" effect.

### Input Fields
- **Default:** 2px chunky border with `outline` token.
- **Focus:** Border color shifts to `primary`, and a 4px hard offset shadow appears instantly.
- **Tactile Feedback:** Use "Outfit Bold" for labels to ensure they are as prominent as the input itself.

### Primitive Accents (The "Vibe" Layer)
Inject "Pop" into the layout using decorative primitive shapes:
- **Squiggles & Dots:** Use the `tertiary` or `quaternary` colors at 20% opacity as background patterns behind profile photos or in the corners of containers.
- **Asymmetry:** If a card is perfectly rectangular, place a 40px circle (`secondary` color) overlapping the top-right corner to break the grid.

## 6. Do's and Don'ts

### Do:
- **Embrace Asymmetry:** Place elements slightly off-center if it improves the "editorial" flow.
- **Use High-Scale Jumps:** Ensure there is a massive difference between your `headline-lg` and `body-md`.
- **Think Tactile:** Ask, "Does this look like I could pick it up off the screen?"

### Don't:
- **No 1px Grays:** Never use standard gray borders or dividers. It kills the "Pop" energy.
- **No Soft Shadows:** Avoid traditional CSS `box-shadow` with large blurs. If it isn't a hard offset or a tonal shift, it doesn't belong here.
- **Don't Over-Round:** Stick to the `md` and `lg` roundedness scale. Avoid making everything a "pill" unless it is a specific Chip component.

### Accessibility Note:
While the design is playful, ensure all text on `primary`, `secondary`, and `tertiary` backgrounds meets WCAG AA contrast ratios by utilizing the `on_primary`, `on_secondary`, etc., tokens strictly.