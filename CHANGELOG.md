# Changelog

## [0.7.0](https://github.com/pockerman/qubit-notes/compare/v0.6.1...v0.7.0) (2026-12-27)


### Features

* **writing:** add a table by choosing its columns and rows ([#89](https://github.com/pockerman/qubit-notes/issues/89)) ([1092111](https://github.com/pockerman/qubit-notes/commit/10921113df8330f8fc4b5f0d10422b7a080a000c))

## [0.6.1](https://github.com/pockerman/qubit-notes/compare/v0.6.0...v0.6.1) (2026-12-17)


### Bug fixes

* **writing:** show the line beside the writing assistant, with a grip ([#87](https://github.com/pockerman/qubit-notes/issues/87)) ([e510b89](https://github.com/pockerman/qubit-notes/commit/e510b891d590aae3cc407957dd8287f0555fb209))

## [0.6.0](https://github.com/pockerman/qubit-notes/compare/v0.5.0...v0.6.0) (2026-12-17)


### Features

* **writing:** drag the line between the editor and the writing assistant to resize it ([#85](https://github.com/pockerman/qubit-notes/issues/85)) ([fc38de1](https://github.com/pockerman/qubit-notes/commit/fc38de1bcdd1e662d95294713d6735dabe256d8a))

## [0.5.0](https://github.com/pockerman/qubit-notes/compare/v0.4.1...v0.5.0) (2026-12-14)


### Features

* **images:** play, pause and move through an animated SVG in a note ([#82](https://github.com/pockerman/qubit-notes/issues/82)) ([d869d89](https://github.com/pockerman/qubit-notes/commit/d869d89f6e9d167b0737a8c10e9ade789b256a78))

## [0.4.1](https://github.com/pockerman/qubit-notes/compare/v0.4.0...v0.4.1) (2026-12-13)


### Bug fixes

* the app waits for audio being made before its database is closed ([#80](https://github.com/pockerman/qubit-notes/issues/80)) ([eaa32e8](https://github.com/pockerman/qubit-notes/commit/eaa32e8f71c40c53cf17a17d9c23a3b718cef851))

## [0.4.0](https://github.com/pockerman/qubit-notes/compare/v0.3.0...v0.4.0) (2026-12-13)


### Features

* **assistant:** stream replies and show what the assistant is doing ([#78](https://github.com/pockerman/qubit-notes/issues/78)) ([b66198f](https://github.com/pockerman/qubit-notes/commit/b66198f518c59b6c3303f25e123a80f4eca04dfb))

## [0.3.0](https://github.com/pockerman/qubit-notes/compare/v0.2.1...v0.3.0) (2026-12-13)


### Features

* **subjects:** a logo for each subject ([#76](https://github.com/pockerman/qubit-notes/issues/76)) ([ba5b514](https://github.com/pockerman/qubit-notes/commit/ba5b514457537eecd46e62d5fd0c992ed2ef8b75))

## [0.2.1](https://github.com/pockerman/qubit-notes/compare/v0.2.0...v0.2.1) (2026-12-08)


### Documentation

* **changelog:** one entry for each change of 0.2.0 ([#74](https://github.com/pockerman/qubit-notes/issues/74)) ([7382009](https://github.com/pockerman/qubit-notes/commit/7382009c8f8c7aabf98eab4c1d370877b2907bc8))

## [0.2.0](https://github.com/pockerman/qubit-notes/compare/v0.1.0...v0.2.0) (2026-12-08)


### ⚠ BREAKING CHANGES

* the environment variables are QUBIT_NOTES_* instead of STUDY_ASSISTANT_*, and the command is qubit-notes instead of study-assistant.

### Features

* a container image of the app, published to GHCR ([b9815e1](https://github.com/pockerman/qubit-notes/commit/b9815e19f60036544a73a6e03e944e426733bebe))
* a navigation menu, and admins give the app its missing keys from the platform's status ([d1f661f](https://github.com/pockerman/qubit-notes/commit/d1f661f960105de24b06d793b380d86ec860cd3a))
* a page for each subject, with its topics; the course page lists subjects ([112852b](https://github.com/pockerman/qubit-notes/commit/112852b4ff95bf80020c397e9abbb0f53bf6e0c2))
* a page for each topic, and a course page that lists only topics ([e0240f7](https://github.com/pockerman/qubit-notes/commit/e0240f78ed53b0a65402f10f6ab21be716257c6c))
* a Python interpreter tool, run in a sandbox like Go ([8a9caa1](https://github.com/pockerman/qubit-notes/commit/8a9caa11700df7eed67f1d41504723bf36b909ef))
* a Tools menu for a subject's tools, chosen when creating it ([c14d109](https://github.com/pockerman/qubit-notes/commit/c14d1090e9d57dec519d97bd93440cc8ac6eb526))
* accept uploads up to 100 MB ([93aab74](https://github.com/pockerman/qubit-notes/commit/93aab7488e787e42729fe3fc67723603db8027d9))
* add a topic to a subject, and see a course's members on their own page ([5fc4dfa](https://github.com/pockerman/qubit-notes/commit/5fc4dfa4b6a22fd45782d3af3f3ae477ea96f4db))
* add assistant router ([#67](https://github.com/pockerman/qubit-notes/issues/67)) ([9fa3fae](https://github.com/pockerman/qubit-notes/commit/9fa3faee6c2b96c343272c995528bbe11c4f1dd3))
* add images while editing a Markdown material ([5ce69b7](https://github.com/pockerman/qubit-notes/commit/5ce69b7d38272dbd59096e30950550cf6aece3f6))
* ask the assistant about the material, in words ([0930812](https://github.com/pockerman/qubit-notes/commit/0930812a6ccb4032fa267cbddbf42ad8eecd9327))
* audio of a material, narrated by the AI and read aloud by OpenAI ([4bddfde](https://github.com/pockerman/qubit-notes/commit/4bddfdebabab33d3aa5cf859a940fd655f77ed50))
* C++ compiler and SQL interpreter tools, each in a sandbox ([e954825](https://github.com/pockerman/qubit-notes/commit/e95482532c17a4ea80cec04bb2ac8fd53ddba970))
* change my email and password in Settings › Account; Settings has a submenu ([91cdf06](https://github.com/pockerman/qubit-notes/commit/91cdf060c56294752c41aa8f9eef4eb2a3bab295))
* check my understanding, with answers typed or said ([642794a](https://github.com/pockerman/qubit-notes/commit/642794a0f31e94840bf6d752098858047d165501))
* choose reviews by course and section, with history per subject ([467236e](https://github.com/pockerman/qubit-notes/commit/467236eb077a6459bb25de6b1820e43fff0ecfd3))
* choose the AI's provider and model in Settings; default models per provider ([804931c](https://github.com/pockerman/qubit-notes/commit/804931ca4e8dfc2f24905272c7c75bd83f42eb00))
* choose the materials to generate from in a drop-down menu, with All ([0f381ed](https://github.com/pockerman/qubit-notes/commit/0f381ed4d6643c6ef57c275d6a563bd1e7172c05))
* choose the materials to generate from in the generate view, and cancel it ([bb694d4](https://github.com/pockerman/qubit-notes/commit/bb694d400996390d0fe891cffa42349eeebcd6f7))
* cognito sign in ([e433413](https://github.com/pockerman/qubit-notes/commit/e4334132344daa2c47aff72dd1671a0732c1a9a2))
* comprehension check ([cc3c6ff](https://github.com/pockerman/qubit-notes/commit/cc3c6ff4a61af09589b371b5324000f63f4fdfd8))
* container image ([0ed6386](https://github.com/pockerman/qubit-notes/commit/0ed6386f26f69cae20f2cf9f952c1379640676ee))
* convert documents ([5edcf74](https://github.com/pockerman/qubit-notes/commit/5edcf7408cb03042bab3f33ac014142469b4d78a))
* convert PDFs and EPUBs to Markdown that students edit ([4e808e6](https://github.com/pockerman/qubit-notes/commit/4e808e6a3b77d66eedfaee144272f784c8b60da1))
* copy the assistant's replies, and rate them with a thumb up or down ([8527d9b](https://github.com/pockerman/qubit-notes/commit/8527d9bacff5623293480c3f3c7d1e227fd4fd03))
* copy, highlight or note a selected passage ([7f882fc](https://github.com/pockerman/qubit-notes/commit/7f882fc2cb62bc5ece83f99f6b869943ba686f74))
* courses shown by their titles, renameable by their creator; rename a topic from its page ([447f190](https://github.com/pockerman/qubit-notes/commit/447f190b7878c34edb504cb85612f04d6a46d83a))
* create a subject or topic on the Add material page, without a file ([5ba4ff9](https://github.com/pockerman/qubit-notes/commit/5ba4ff94ab5f9b2baad1c18505a8a4e2f8f19d1a))
* create subjects before their topics, and delete empty ones ([6b45f83](https://github.com/pockerman/qubit-notes/commit/6b45f8391d596e7011a3fa970083f225ddcad4c9))
* deploy aws ([e68cb59](https://github.com/pockerman/qubit-notes/commit/e68cb598cf8f1003f4d5146b867364dc87a925e3))
* deploy the app on AWS with Terraform ([0f6e898](https://github.com/pockerman/qubit-notes/commit/0f6e8988df60774c58bdd7805e7dc015d3da3e64))
* **deploy:** deploy the app on Hetzner Cloud with Terraform ([#52](https://github.com/pockerman/qubit-notes/issues/52)) ([a32acc1](https://github.com/pockerman/qubit-notes/commit/a32acc1ed2a3a0523ffa0eb191f8c2e642d4c229))
* download a subject as a zip, with its material and flashcards ([080a076](https://github.com/pockerman/qubit-notes/commit/080a076e9e8fa8b3c47397b22605ee662091aecf))
* embed material with bge-small-en-v1.5, named on every ingestion ([2daa21f](https://github.com/pockerman/qubit-notes/commit/2daa21f6c723432c9aac96e7ac41972603a875c1))
* flashcards of the sections the student chooses, or of a selection's ([#65](https://github.com/pockerman/qubit-notes/issues/65)) ([83e8e43](https://github.com/pockerman/qubit-notes/commit/83e8e438cdcb11c123ef6e97fc6ebd4dbf0d2f4a))
* flashcards, and reviews of them by spaced repetition ([9436903](https://github.com/pockerman/qubit-notes/commit/943690341ff4c6aa1428601b774fa6527ad69fbc))
* give the app's keys in Settings; the platform's status sends admins there ([9365c95](https://github.com/pockerman/qubit-notes/commit/9365c950228c4d07c98734dda6b3a66a5f033c91))
* images in Markdown material, uploaded with it, added while writing, or added when missing ([ed334f5](https://github.com/pockerman/qubit-notes/commit/ed334f592b1bd400c1a4f554ad0867735cc6cfef))
* **images:** SVG images, kept only if they are drawings ([#70](https://github.com/pockerman/qubit-notes/issues/70)) ([e9ef3e2](https://github.com/pockerman/qubit-notes/commit/e9ef3e201dbf38cdbd36ed0b3165b4bc7ece50d1))
* keep a PDF's or an EPUB's lessons with it as their original ([2b6b5ef](https://github.com/pockerman/qubit-notes/commit/2b6b5ef13ffc59dffc225bfbe8542b739e286186))
* keep every review, the sections opened and the AI's usage ([6c912a0](https://github.com/pockerman/qubit-notes/commit/6c912a0a77701fb490e56937c87d60bd06777157))
* keep papers under My papers, each studied whole, apart from courses ([ccd7546](https://github.com/pockerman/qubit-notes/commit/ccd7546d43c732e121f3535cb4d96635a66ffc3e))
* keep the app's data in Postgres, with Alembic migrations ([2cad0dd](https://github.com/pockerman/qubit-notes/commit/2cad0dde75eb0edc77da69acd40a88b80457ab8e))
* make a subject's lessons from a PDF, an EPUB or a Markdown document ([39c81d2](https://github.com/pockerman/qubit-notes/commit/39c81d205b8ea629e0cd3a81ef961dacb0c98204))
* manage courses, materials and sharing in the browser ([61e695b](https://github.com/pockerman/qubit-notes/commit/61e695bf287afb1f11a641e46553434236758caf))
* materials grouped by course, subject and topic, and shared courses ([bfb41fa](https://github.com/pockerman/qubit-notes/commit/bfb41fa2b508eacbffd713ab165d080316710dfd))
* next and previous material, and AI-generated material from a topic's materials ([717017f](https://github.com/pockerman/qubit-notes/commit/717017f9a2b64d99167ef3bdeaaac703caa2af26))
* NumPy in the Python sandbox ([#68](https://github.com/pockerman/qubit-notes/issues/68)) ([4ec9b79](https://github.com/pockerman/qubit-notes/commit/4ec9b79a7fa51c54c590a962854b3e86e1b50f04))
* owners set the order in which a subject's topics are read ([29f0d7f](https://github.com/pockerman/qubit-notes/commit/29f0d7f48b6cbc76ec0458e23bfd194155325dd0))
* prompt versions ([#49](https://github.com/pockerman/qubit-notes/issues/49)) ([29a45f5](https://github.com/pockerman/qubit-notes/commit/29a45f5030888bce1c814fd67ae6971677b4912a))
* rate the writing assistant's replies with a thumb up or down ([7ad8910](https://github.com/pockerman/qubit-notes/commit/7ad8910e9c570e11eb952e69b26f56c1696ad693))
* read material section by section, and download it ([35cbfce](https://github.com/pockerman/qubit-notes/commit/35cbfcebce92216459ffcaefa299bd28235d9e85))
* read the whole material, with the reader's header in view ([#47](https://github.com/pockerman/qubit-notes/issues/47)) ([d614b2d](https://github.com/pockerman/qubit-notes/commit/d614b2d51fb9f95bfe2ccecccc37d4bf2fce7af6))
* references between topics, materials and sections of a course ([2548974](https://github.com/pockerman/qubit-notes/commit/2548974e718fa2cf5b569ea10ba16b088e58b407))
* rename qubit notes ([c80b442](https://github.com/pockerman/qubit-notes/commit/c80b442263e8bbf2a11168dd908ef77ff1a780bc))
* report the platform's health from gogi's health service ([6dce69f](https://github.com/pockerman/qubit-notes/commit/6dce69f18b410f8f11f63498a0ef33a9ff616215))
* **repository:** push the material a student wrote, with its images ([#55](https://github.com/pockerman/qubit-notes/issues/55)) ([34b82b6](https://github.com/pockerman/qubit-notes/commit/34b82b6ecdb397271011e5dc96084668991c1e0d))
* run as an application of gogi with its own key ([cef8217](https://github.com/pockerman/qubit-notes/commit/cef8217786c81f5ca22c1909f9bb162704cc743c))
* run Go programs in a sandbox, and attach tools to subjects ([eb69b77](https://github.com/pockerman/qubit-notes/commit/eb69b779fa2cf241b1c594e0173b423e362780da))
* run on the app's own platform, with gogi optional ([5159305](https://github.com/pockerman/qubit-notes/commit/51593058a8999093c7e77a034565c4d63cb08319))
* **sandbox:** bitsim in the Python sandbox, for the robotics lessons ([#69](https://github.com/pockerman/qubit-notes/issues/69)) ([0f735aa](https://github.com/pockerman/qubit-notes/commit/0f735aa10648fdc501bf53fc2bc921fb6e06a267))
* show a student's review history on the Reviews page ([1309e87](https://github.com/pockerman/qubit-notes/commit/1309e876fd18ed5e21b9e255435d37d3cadf83e3))
* show a subject's originals on its page, each hidden until shown ([5307d17](https://github.com/pockerman/qubit-notes/commit/5307d1716c96bbe4abe6ebba7eacac7fb3f772e4))
* sign students in with Amazon Cognito ([d526ae1](https://github.com/pockerman/qubit-notes/commit/d526ae13470748dd6187b90f0a30673945d9679c))
* standalone platform ([6cf1698](https://github.com/pockerman/qubit-notes/commit/6cf169858a6aa30c995f26f2eec6d07c1a3c8053))
* start from my courses, create courses and topics, edit material ([f1c989d](https://github.com/pockerman/qubit-notes/commit/f1c989d2eb9db8bb841a4277be22c81c88bf8269))
* subject repository ([#50](https://github.com/pockerman/qubit-notes/issues/50)) ([4bba5de](https://github.com/pockerman/qubit-notes/commit/4bba5de9fc580c20e07d51cf51774350390096d4))
* subjects and topics shown by the names typed, renameable, and next/previous by topic ([607cfc5](https://github.com/pockerman/qubit-notes/commit/607cfc59fdf5a4a5087a64b9e8d9d0e4c2735e80))
* summaries and quizzes of a section, a document or a topic ([b6d9b38](https://github.com/pockerman/qubit-notes/commit/b6d9b38419fd1560fe10648e26057e22fe94df48))
* take notes on passages of texts and moments of videos ([ea87d9b](https://github.com/pockerman/qubit-notes/commit/ea87d9b669b6627d045ade50a1f209d5857bd7f9))
* the creator of a course can delete it, and everything in it ([0a7e3d5](https://github.com/pockerman/qubit-notes/commit/0a7e3d511095ddcddc7dc4c4d447b734536b0b9b))
* the writing assistant, which writes material from the web, citing it ([2a828d5](https://github.com/pockerman/qubit-notes/commit/2a828d5815c99bcb1faa626ada2ee7044651885d))
* trace every call to the AI to Langfuse ([#48](https://github.com/pockerman/qubit-notes/issues/48)) ([d4aa98f](https://github.com/pockerman/qubit-notes/commit/d4aa98f04576d717e0a6ab3c4b77c0f12d027edb))
* typeset LaTeX mathematics in Markdown with KaTeX ([e6ca4b6](https://github.com/pockerman/qubit-notes/commit/e6ca4b65d1c642030c55ab2a83afb84c73b41e67))
* **ui:** an icon for the app's tab, and icons beside the buttons' and menu's words ([#60](https://github.com/pockerman/qubit-notes/issues/60)) ([54da157](https://github.com/pockerman/qubit-notes/commit/54da1570e77523752e60c7cdc8dad8659cc66fab))
* **ui:** an icon for the app's tab, and icons beside the buttons' and menu's words ([#61](https://github.com/pockerman/qubit-notes/issues/61)) ([6d686fc](https://github.com/pockerman/qubit-notes/commit/6d686fcc07d7bc077dd1f1d11994bbbf2f3d4537))
* **ui:** close new-subject and new-topic forms with a ✕, back as buttons, who's signed in in the menu ([#59](https://github.com/pockerman/qubit-notes/issues/59)) ([68cdc1f](https://github.com/pockerman/qubit-notes/commit/68cdc1f6449d580c5a18d1e8715964003588c30d))
* **ui:** teal and tangerine, reading-order buttons, and finishing material ([#57](https://github.com/pockerman/qubit-notes/issues/57)) ([4edc710](https://github.com/pockerman/qubit-notes/commit/4edc710408cde930aa481256202de6dcf43ec7d1))
* **ui:** the app's logo, |Q⟩, beside its name in the bar and as its tab icon ([#62](https://github.com/pockerman/qubit-notes/issues/62)) ([09b35e1](https://github.com/pockerman/qubit-notes/commit/09b35e10dba8bb91181bc6839f66e2d197b1e482))
* **ui:** white, with teal headings, in either theme, and fitted to a phone ([#64](https://github.com/pockerman/qubit-notes/issues/64)) ([b9e6f75](https://github.com/pockerman/qubit-notes/commit/b9e6f7549f4599bbb779355099b48999544723da))
* write a topic's material from scratch in a Markdown editor ([c5c7f6b](https://github.com/pockerman/qubit-notes/commit/c5c7f6b18fe6f4c9f8f4d94e77c5bdda23a1fb4a))


### Bug fixes

* **ai:** ask Anthropic's models for JSON with structured outputs ([#54](https://github.com/pockerman/qubit-notes/issues/54)) ([b89ebd2](https://github.com/pockerman/qubit-notes/commit/b89ebd2e3292ea0ba36c14006392a011efcaf465))
* **deploy:** give the app its secret key on AWS ([#53](https://github.com/pockerman/qubit-notes/issues/53)) ([099fc3d](https://github.com/pockerman/qubit-notes/commit/099fc3dc4702e9cb868a2c3467b8d145e1c1cd82))
* embed a document's chunks a few at a time, so a long one doesn't run the machine out of memory ([7773900](https://github.com/pockerman/qubit-notes/commit/7773900082e60da016ae9c94812f5db6d04c421c))
* hide a reader's flashcards from their reviews once they're removed from the course ([ec5ea86](https://github.com/pockerman/qubit-notes/commit/ec5ea866f2a9b3b43c267497bd85e71b7e173b4f))
* highlights in light yellow, on passages over lines and formatting ([51a1b84](https://github.com/pockerman/qubit-notes/commit/51a1b845470c9ac984273495e452dbb8cd0617e8))
* **images:** SVG diagrams with HTML labels, as diagrams.net draws them ([#71](https://github.com/pockerman/qubit-notes/issues/71)) ([84ccb45](https://github.com/pockerman/qubit-notes/commit/84ccb456f41176aa7dd7eb0e939f770b42e9823c))
* **reader:** no ticks on opened sections, a line to resize the panel, and replies shown from the question ([#66](https://github.com/pockerman/qubit-notes/issues/66)) ([a305e2e](https://github.com/pockerman/qubit-notes/commit/a305e2eb5f6885f10a258e46fc326e3e7364217b))
* reject uploads over a size limit instead of failing with a 500 ([9a1d2fb](https://github.com/pockerman/qubit-notes/commit/9a1d2fbe6569dedadb12a3c42065fd09b6f335f3))
* show a tool's name once in the tools to attach ([c3bdcda](https://github.com/pockerman/qubit-notes/commit/c3bdcdae82761d7ed3f497a27970c14c958af241))
* show code in Markdown as written, a comment in it no heading ([d384e96](https://github.com/pockerman/qubit-notes/commit/d384e96cddc4818035ad166e876dda0e29ae863f))
* show every AI provider, and review cards by subject and section ([7f91965](https://github.com/pockerman/qubit-notes/commit/7f91965784f428e1ab62a88092f4a993c84ba74d))
* show links written in HTML, &lt;a href="..."&gt;label&lt;/a&gt;, as links ([7f41c79](https://github.com/pockerman/qubit-notes/commit/7f41c79727d365349de7950319bcb0281258c73f))
* show only subjects first in Reviews, with all their cards ([3fab7ae](https://github.com/pockerman/qubit-notes/commit/3fab7ae088647a4859e5f58eb7ea64e09c0bd726))
* tabs for My courses and My papers, keys shown and removable, a provider chosen per student, notes by their passage ([467f5df](https://github.com/pockerman/qubit-notes/commit/467f5df0ca4b995ddde3ebb3ddca3e1cc52da8c4))
* **ui:** close a subject's repository and tools panels with a ✕ ([#51](https://github.com/pockerman/qubit-notes/issues/51)) ([e81906e](https://github.com/pockerman/qubit-notes/commit/e81906e2e9006fe31c583dcb83d098dcc193b7e0))
* **ui:** render sublists and underscore emphasis in Markdown ([#56](https://github.com/pockerman/qubit-notes/issues/56)) ([059378a](https://github.com/pockerman/qubit-notes/commit/059378af31aeb8486f59f287479713964b148314))
* write course, subject and topic names the way they are stored ([87e498d](https://github.com/pockerman/qubit-notes/commit/87e498d2ba4675eaf9cf35598a833758edf9f68e))


### Performance

* load KaTeX only when a page has mathematics ([a4b4790](https://github.com/pockerman/qubit-notes/commit/a4b47904316ad4a89872f851b619ccd7a456c054))


### Refactoring

* keep the AI prompts in a prompts folder ([1de9b01](https://github.com/pockerman/qubit-notes/commit/1de9b01062d8c72845d671384b8cf0565cac82cf))
* rename the app to qubit-notes ([3c647ef](https://github.com/pockerman/qubit-notes/commit/3c647ef24c9c7f90b637db2440d608026fc61add))


### Documentation

* list qubit-notes' features in the README; fold BDD into Development ([090bca2](https://github.com/pockerman/qubit-notes/commit/090bca2e97087ff28b6fe3a52ffa60a0810ab498))
* the app's logo at the top of the README ([#63](https://github.com/pockerman/qubit-notes/issues/63)) ([67e1055](https://github.com/pockerman/qubit-notes/commit/67e10557f18cb2eb480d251b4a1b9b48c13f7168))
