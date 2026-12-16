# TypeScript and JavaScript: file names and frontend layout

The rules of `code-standards` §4.5 and §4.6 for TypeScript and JavaScript projects. Read this file before you name or place a file in one.

### 4.5 File and folder names

TypeScript and JavaScript source files (`.ts`, `.tsx`, `.js`, `.jsx`, `.mjs`) and their folders; other file types keep their own conventions.

- **Folders:** `kebab-case` (`order-history/`, `payment-methods/`). Framework folder syntax stays as the framework requires (`[id]`, `[...slug]`, `(group)`, `_private`, `@slot`).
- **Files:** `<use><PascalName>[.<word>].<ext>`.
  - `<PascalName>` names the thing the file holds, not its layer or folder: `Invoice`, `CheckoutPage`, `PaymentGateway`. When the file's main export is one component or one hook, the file name equals that export's name.
  - `<use>` only when the file's main export is one React hook: `useCart.ts`, `useSessionTimer.tsx`. The file exports a hook with exactly that name. A file that holds several hooks takes no `use` prefix.
  - `<word>` is one optional lower-case word that says what kind of file it is (`service`, `controller`, `client`, `constants`, `errors`): `Invoice.service.ts`, `Payment.errors.ts`. At most one word per file.
- **A word only when needed.** Ask in order; the first match decides:
  1. One React hook: `use<PascalName>.<ext>`. Never add a word that says what kind of hook it is (no `.query`, `.mutation`, `.state`).
  2. One React component, pages included: `<ComponentName>.tsx`, no word.
  3. A tool, framework, config or layer rule selects the file by its word (a module or role suffix, a lint or test glob), or the project's naming document requires a word in that package: the word is needed.
  4. The word keeps same-named files in one folder apart (`Cart.api.ts` next to `Cart.constants.ts`): the word is needed.
  5. Otherwise no word. Never add one by habit or to match neighbours.
- **One meaning, one word.** Use the naming document's word for this kind of file; if it has none, pick one plain lower-case word for what the file holds, never a vague one (`helper`, `util`, `utils`, `misc`, `common`, `types`, `component`), and list it in your unit record or report for the planner to add.
- **No repeated word.** The base name does not end with its own word, singular or plural: `Payment.errors.ts`, not `PaymentError.errors.ts`; `Shipping.contract.ts`, not `ShippingContracts.contract.ts`. Exported identifiers keep their own names (`PaymentError` lives in `Payment.errors.ts`).
- **Tests:** append the project's test suffix to the full name of the file under test: `Invoice.service.spec.ts`, `useCart.test.ts`, `CheckoutPage.test.tsx`. Tests of one file split by scenario add one lower-case variant right before the suffix (`Invoice.service.refund.spec.ts`). A variant never stands in for a word and appears only on test files.
- **Kept as the tool requires:** framework-fixed names (`index.ts`, entry files such as `main.ts`, `*.d.ts`, framework route files such as `page.tsx` or `layout.tsx`), tool configs at a package root (`vite.config.ts`, `eslint.config.mjs`), and generated code.
- Types-only and re-export-only files get no name: merge them into a neighbour (§4.4).
- **Project detail:** when the project profile has a `Naming:` line, that document adds the project's words, framework names and stricter rules (for example "word required" in a package). It never loosens this section. Without one, this section applies alone.
- **Existing files:** name new files and folders by this section. Rename an existing file only when your task says so. A rename changes paths and imports, not exported identifiers or public package entry points.

### 4.6 Frontend app layout

Every frontend app uses this tree; a folder appears only when the app needs it:

```
<app-name>/
  public/             static files served as-is
  src/
    app/              Next.js app route files (routes, layouts, route handlers) only; each page renders its view
    assets/           files the bundler imports (not served as-is)
      images/
      styles/
        global.css    the only stylesheet the app imports: framework and shared theme imports, then base.css and app.css
        base.css      resets and plain HTML element styles (`@layer base`)
        app.css       this app's own component and utility styles
    components/       UI components shared by several pages or features
      layouts/        page layouts
    apis/             API config and clients
      client/         browser-side calls
      server/         server-side calls
        restful/
        graphql/
    configs/          env readers, endpoints, routes, app constants
    features/         one folder per business feature: its data access, state, hooks and components reused across pages
    libs/             setup and wrappers of third-party libraries
    utils/            pure helpers with no app state or I/O
    views/            one folder per page: the page view and every component used only on that page
```

- A component used by one page lives in that page's `views/` folder; when a second page or feature needs it, move it to `features/` (feature-bound) or `components/` (generic).
- `app/` holds no UI beyond rendering a view, layout or loading/error state.
- Styles: the app entry (root layout or `main`) imports only `assets/styles/global.css`; a new stylesheet is imported from `global.css`, never from a component.
- An existing app with a different tree: new code goes in the matching folder of this tree when it exists, else in the app's current folder; moving old folders is a planned task, never a side effect. Record the difference in the unit record.
