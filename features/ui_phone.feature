@ui
Feature: The app on a phone
  As a student
  I want the app to fit my phone's screen
  So that I can read and study on it as well as on a computer

  On a phone's screen, no page is wider than the screen: what doesn't fit on a line goes on the
  next. The bar keeps the app's name and its menu on one line, with the platform's status under
  them. The reader's header scrolls away with the page, so the text has the screen, and a panel
  opened beside the text, such as the assistant, comes before it, where it is seen at once.

  Background:
    Given I am signed in as "maria"
    And I have uploaded "fem-notes.md" to "aeronautics/numerical-methods/finite-elements" with the content:
      """
      # 1 Introduction
      The finite element method divides a domain into small elements.

      # 2 Shape functions
      Shape functions interpolate the solution inside each element.
      """
    And I am on a phone

  Scenario: The bar keeps the app's name and its menu on one line
    Then the app's name and the menu are on one line of the bar

  Scenario: My courses fit the screen
    Then the page is no wider than the screen

  Scenario: A course fits the screen
    When I open the course "Aeronautics"
    Then the page is no wider than the screen

  Scenario: The reader fits the screen, with all its actions
    When I open the course "Aeronautics"
    And I open "fem-notes.md" to read it
    Then the page is no wider than the screen
    And each of "Edit, Download, AI, Check understanding, Flashcards, Audio" is within the screen

  Scenario: The assistant comes before the text
    When I open the course "Aeronautics"
    And I open "fem-notes.md" to read it
    And I open the assistant
    Then I see the assistant before the material's text
