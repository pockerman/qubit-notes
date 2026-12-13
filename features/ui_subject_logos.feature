@ui
Feature: The logos of subjects in the browser
  As a student who writes a course
  I want to give a subject a logo from its page
  So that its subjects are told apart at a glance in the course

  The owners of a course choose "Add logo" on a subject's page and pick an image; the logo is
  shown beside the subject's name on its page, and beside it in the course. "Change logo" picks
  another, and "Remove logo" takes it away. Readers of the course see the logo, but not the buttons.

  Background:
    Given I am signed in as "maria"
    And I have uploaded "go-basics.md" to "go/programming/basics"

  Scenario: Add a logo on the subject's page, and see it in the course
    When I open the course "Go"
    And I open the subject "Programming"
    And I add the logo "gopher.png" to the subject
    Then I see the logo of "Programming" on its page
    When I go back to the course
    Then I see the logo of "Programming" in the course

  Scenario: Remove a subject's logo
    Given I have given the subject "programming" of "go" the logo "gopher.png"
    When I open the course "Go"
    And I open the subject "Programming"
    And I remove the subject's logo
    Then I don't see the logo of "Programming" on its page

  Scenario: A file that isn't an image is not a logo
    When I open the course "Go"
    And I open the subject "Programming"
    And I add the logo "notes.txt" to the subject
    Then I am told in the page that "notes.txt" is not an image
    And I don't see the logo of "Programming" on its page

  Scenario: Readers see the logo, but can't change it
    Given I have given the subject "programming" of "go" the logo "gopher.png"
    And I have shared the course "go" with "tom" as a reader
    When I sign in as "tom"
    And I open the course "Go"
    And I open the subject "Programming"
    Then I see the logo of "Programming" on its page
    And I can't add or remove a logo
