@ui
Feature: Asking the assistant in the browser
  As a student
  I want to ask the assistant from the page I am reading
  So that I can get answers, summaries and quizzes as I read

  An "AI" button next to "Edit" and "Download" opens the assistant beside the text ("Check understanding", after
  it, opens the comprehension check, "Flashcards" makes flashcards of the sections chosen, and "Audio" the
  material's audio: see Checking my understanding in the browser, Flashcards and reviews in the browser and Audio of
  a material in the browser). Summaries and quizzes are asked for there, in words: there are no
  separate buttons for them.

  The line between the text and the assistant can be dragged, or moved with the arrow keys once
  it has the focus, to give the assistant more or less of the page; the width chosen is kept in
  the browser. A reply that comes is shown from the start, under what was asked, however long the
  conversation and its replies are.

  The assistant offers to choose which of Anthropic and OpenAI answers, each with its model (see
  The AI's model). One the app has no key for is shown, but can't be chosen: pointing at it, or
  moving to it from the keyboard, says above it that it isn't available as its API key is missing.
  The choice is the student's, kept in their browser, for everything the AI does for them.

  Background:
    Given I am signed in as "maria"
    And I have uploaded "fem-notes.md" to "aeronautics/numerical-methods/finite-elements" with the content:
      """
      # 1 Introduction
      The finite element method divides a domain into small elements.

      # 2 Shape functions
      Shape functions interpolate the solution inside each element.
      """

  Scenario: Ask a question while reading
    When I open the course "Aeronautics"
    And I open "fem-notes.md" to read it
    And I open the assistant
    And I ask "What does the finite element method divide a domain into?"
    Then I see an answer that cites "1 Introduction"
    And I see the text "The finite element method divides a domain into small elements."

  Scenario: Summarise the section being read
    When I open the course "Aeronautics"
    And I open "fem-notes.md" to read it
    And I open the assistant
    And I ask "Summarise this section"
    Then I see a summary drawn from "1 Introduction"

  Scenario: Take a quiz on the whole document
    When I open the course "Aeronautics"
    And I open "fem-notes.md" to read it
    And I open the assistant
    And I ask "Quiz me with 2 questions on the whole document"
    And I answer every question with its first choice
    Then I see that I scored 2 out of 2

  Scenario: Summarise a topic
    When I open the course "Aeronautics"
    And I open the topic "Finite elements"
    And I open the assistant
    And I ask "Summarise this topic"
    Then I see a summary drawn from "1 Introduction"

  Scenario: There are no separate summary and quiz buttons
    When I open the course "Aeronautics"
    And I open "fem-notes.md" to read it
    Then I see the buttons "Edit, Download, AI, Check understanding, Flashcards, Audio" together
    But I see no "Summarise" or "Quiz me" button

  Scenario: Choose which provider answers, where the app has the keys of both
    Given qubit-notes has the key "sk-ant-test" for "anthropic" in its settings
    And qubit-notes has the key "sk-openai-test" for "openai" in its settings
    When I open the course "Aeronautics"
    And I open "fem-notes.md" to read it
    And I open the assistant
    Then I can choose the AI from "Anthropic · claude-sonnet-5-5, OpenAI · gpt-5"
    When I choose the AI "OpenAI · gpt-5"
    And I ask "What does the finite element method divide a domain into?"
    Then I see an answer that cites "1 Introduction"
    And the AI answered with "gpt-5" of "openai"

  Scenario: A provider without its key can't be chosen, and says why
    Given qubit-notes has the key "sk-ant-test" for "anthropic" in its settings
    When I open the course "Aeronautics"
    And I open "fem-notes.md" to read it
    And I open the assistant
    Then I can choose the AI from "Anthropic · claude-sonnet-5-5, OpenAI · gpt-5"
    And the AI chosen is "Anthropic · claude-sonnet-5-5"
    When I point at the AI "OpenAI · gpt-5"
    Then I am told above it that it is not available, as its API key is missing
    When I choose the AI "OpenAI · gpt-5"
    Then the AI chosen is "Anthropic · claude-sonnet-5-5"

  Scenario: A long reply is shown from what I asked
    When I open the course "Aeronautics"
    And I open "fem-notes.md" to read it
    And I open the assistant
    And I ask "Quiz me with 20 questions on the whole document"
    And I ask "Write a new quiz with 20 questions on the whole document"
    Then what I asked, "Write a new quiz with 20 questions on the whole document", is in view in the assistant

  Scenario: Give the assistant more of the page by dragging the line beside it
    When I open the course "Aeronautics"
    And I open "fem-notes.md" to read it
    And I open the assistant
    And I drag the line between the text and the assistant 150 pixels to the left
    Then the assistant is 150 pixels wider
    When I drag the line between the text and the assistant 75 pixels to the right
    Then the assistant is 75 pixels wider than it was at first
    When I come back to the page later
    And I open the assistant
    Then the assistant is 75 pixels wider than it was at first

  Scenario: Move the line beside the assistant with the keyboard
    When I open the course "Aeronautics"
    And I open "fem-notes.md" to read it
    And I open the assistant
    And I move the line between the text and the assistant to the left with the arrow keys
    Then the assistant is wider than it was at first
