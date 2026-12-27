@ui
Feature: Writing material in the browser
  As a student
  I want to write a topic's material in an editor on screen
  So that I can type or paste my notes and see them formatted before I save them

  The editor has a "Write" tab, where the Markdown is typed or pasted, and a "Preview" tab,
  which shows it formatted the way the reader will.

  "Add table" asks how many columns and rows a table has, and puts it, empty, below the line the
  cursor is in, with its first heading selected to be typed over.

  Background:
    Given I am signed in as "maria"
    And I have created the course "aeronautics"
    And I have created the topic "numerical-methods/finite-elements" in "aeronautics"

  Scenario: Write a material in a topic
    When I open the course "Aeronautics"
    And I write material in the topic "Finite elements"
    And I name it "Shape functions"
    And I type:
      """
      # 1 Shape functions
      Shape functions interpolate the solution inside each element.
      """
    And I save it
    Then I am on the topic "Numerical methods" › "Finite elements"
    And I see its materials "shape-functions.md"
    When I open "shape-functions.md" to read it
    Then I see the text "Shape functions interpolate the solution inside each element."

  Scenario: Preview the material before saving it
    When I open the course "Aeronautics"
    And I write material in the topic "Finite elements"
    And I type:
      """
      The **main** idea, in a table:

      | Element | Nodes |
      |---------|-------|
      | Linear  | 2     |
      """
    And I preview it
    Then "main" is in bold
    And I see a table with the columns "Element, Nodes"
    When I go back to writing
    Then the text I typed is still there

  Scenario: Add a table by choosing its columns and rows
    When I open the course "Aeronautics"
    And I write material in the topic "Finite elements"
    And I type:
      """
      The elements compared:
      What follows the table.
      """
    And I put the cursor after "The elements"
    And I add a table of 2 columns and 3 rows
    And I type "Element" over what is selected
    Then the text is:
      """
      The elements compared:

      | Element | Column 2 |
      | -------- | -------- |
      |          |          |
      |          |          |
      |          |          |

      What follows the table.
      """
    When I preview it
    Then I see a table with the columns "Element, Column 2"
    And the table has 3 rows below its headings
    And I see the text "What follows the table."

  Scenario: Add a table to a material being edited
    Given I have uploaded "fem-notes.md" to "aeronautics/numerical-methods/finite-elements" with the content:
      """
      # 1 Elements
      The elements compared.
      """
    When I open the course "Aeronautics"
    And I open "fem-notes.md" to read it
    And I start editing it
    And I add a table of 1 column and 2 rows
    And I save my changes
    Then I see a table with the columns "Column 1"
    And the table has 2 rows below its headings

  Scenario: Preview mathematics before saving it
    When I open the course "Aeronautics"
    And I write material in the topic "Finite elements"
    And I type:
      """
      The stiffness matrix is $K = \int_\Omega B^T D B \, d\Omega$.
      """
    And I preview it
    Then "K = \int_\Omega B^T D B \, d\Omega" is typeset as mathematics, in the text

  Scenario: Leaving without saving asks first
    When I open the course "Aeronautics"
    And I write material in the topic "Finite elements"
    And I type:
      """
      Notes I have not saved yet.
      """
    And I cancel, but choose to keep writing
    Then the text I typed is still there

  Scenario: A reader of a shared course is not offered to write material
    Given the student "maria" has shared the course "aeronautics" with "tom" as a reader
    And I am signed in as "tom"
    When I open the course "Aeronautics"
    And I open the topic "Finite elements"
    Then I am not offered to write material
