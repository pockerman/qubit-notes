@ui
Feature: The navigation bar
  As a student
  I want the app's bar to show whether the platform is working and to keep its links in a menu
  So that it stays tidy, and an admin can fix what the platform is missing from where it shows

  The bar has the app's name, with the platform's status next to it, and on the right a menu,
  which says first who is signed in, "Signed in as …", then offers My courses, My papers, Reviews,
  Settings and Sign out. Settings opens a submenu of its views:
  AI model (see Settings in the browser), Account (see My account in the browser) and Usage (see
  The AI's usage in the browser). Where the
  platform is degraded, its status can be opened to see why, in plain words. A missing key is
  "The app is missing a key.", naming neither the provider nor the setting that holds it: an
  admin is told to head to Settings to give it, with a link to its AI model view (see Settings in
  the browser); anyone else is told to ask an admin.

  The app is white, with its headings in the bar's teal, whatever the theme of the student's
  computer: in dark mode too.

  The app's logo writes its initial as a qubit's state is written, |Q⟩, with the closing bracket in
  tangerine. It is beside the app's name in the bar, and, on the bar's teal, the app's icon in the
  browser's tab and on a phone's home screen. Its buttons and menu items have a small icon before
  their words, in their colour: the words stay, and are what the button is called, so the icon only
  helps the eye find it.

  Scenario: The app's logo, beside its name in the bar
    Given I am signed in as "maria"
    Then I see the app's logo beside its name in the bar

  Scenario: The app is white in dark mode too
    Given my computer is in dark mode
    And I am signed in as "maria"
    Then the page is white, with its headings in the app's teal

  Scenario: The app's icon, in the browser's tab
    Given I am signed in as "maria"
    Then the browser's tab shows the app's icon

  Scenario: Icons beside the words
    Given I am signed in as "maria"
    And I have created the course "aeronautics"
    When I open the menu
    Then each of "My courses, My papers, Reviews, Settings, Sign out" in the menu has an icon before its words
    When I open the course "Aeronautics"
    Then each of "Add material, New subject, New topic, Members" has an icon before its words

  Scenario: The bar
    Given I am signed in as "maria"
    Then I see the platform's status next to the app's name
    When I open the menu
    Then I see "Signed in as maria" at the top of the menu
    And it offers "My courses, My papers, Reviews, Settings, Sign out"
    When I open "Settings" in the menu
    Then it offers "AI model, Account, Usage" under "Settings"

  Scenario: My courses, from the menu
    Given I am signed in as "maria"
    And I have created the course "aeronautics"
    When I open the course "Aeronautics"
    And I choose "My courses" from the menu
    Then I see my courses

  Scenario: Sign out, from the menu
    Given I am signed in as "maria"
    When I choose "Sign out" from the menu
    Then I am asked who I am

  Scenario: An admin is sent to Settings to give the app its missing key
    Given qubit-notes is running without a key for "anthropic"
    And qubit-notes has a secret to keep the keys it is given with
    And "alex" is an admin of qubit-notes
    And I am signed in as "alex"
    Then the platform's status says "Platform degraded: ai"
    When I open the platform's status
    Then I am told the app is missing a key
    And I am not shown "Anthropic"
    And I am not shown the setting "QUBIT_NOTES_ANTHROPIC_API_KEY"
    And I am not offered to give it a key
    When I head to Settings from the platform's status
    And I give the "Anthropic" key "sk-ant-test" in the settings
    Then the platform's status says "Platform connected"

  Scenario: A student who is not an admin is told to ask one
    Given qubit-notes is running without a key for "anthropic"
    And "alex" is an admin of qubit-notes
    And I am signed in as "maria"
    When I open the platform's status
    Then I am told the app is missing a key
    And I am not shown "Anthropic"
    And I am told to ask an admin to give it
    And I am not offered to give it a key
