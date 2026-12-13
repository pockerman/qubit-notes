Feature: The logos of subjects
  As a student who writes a course
  I want to give each subject a logo
  So that its subjects are told apart at a glance

  The owners of a course give a subject a logo by uploading an image: PNG, JPEG, GIF, WebP or
  SVG, of up to 1 MB. An SVG must be a drawing that can be shown safely, as the images of material
  must (see Images in Markdown material). A subject has no logo until it is given one; a new logo
  takes the place of the old one, and the owners can take it away. Everyone the course is shared
  with sees the logo; only its owners change it. The logo goes with the subject when it is deleted.

  Background:
    Given I am the student "maria"
    And I have created the course "languages"
    And I have created the subject "Programming in Go" in "languages"

  Scenario: A subject has no logo until it is given one
    Then the subject "programming-in-go" of "languages" has no logo

  Scenario Outline: Give a subject a logo
    When I give the subject "programming-in-go" of "languages" the logo "<logo>"
    Then the subject "programming-in-go" of "languages" has the logo "<logo>"

    Examples:
      | logo        |
      | gopher.png  |
      | gopher.jpg  |
      | gopher.gif  |
      | gopher.webp |
      | gopher.svg  |

  Scenario: Give a logo to a subject made by uploading to it
    Given I have uploaded "notes.md" to "languages/programming/basics"
    When I give the subject "programming" of "languages" the logo "gopher.png"
    Then the subject "programming" of "languages" has the logo "gopher.png"

  Scenario: A new logo takes the place of the old one
    Given I have given the subject "programming-in-go" of "languages" the logo "gopher.png"
    When I give the subject "programming-in-go" of "languages" the logo "gopher.svg"
    Then the subject "programming-in-go" of "languages" has the logo "gopher.svg"
    And the version of its logo has changed

  Scenario: Take a subject's logo away
    Given I have given the subject "programming-in-go" of "languages" the logo "gopher.png"
    When I take away the logo of the subject "programming-in-go" of "languages"
    Then the subject "programming-in-go" of "languages" has no logo

  Scenario: A file that isn't an image is not a logo
    When I give the subject "programming-in-go" of "languages" the logo "notes.txt"
    Then I am told "notes.txt" is not an image
    And the subject "programming-in-go" of "languages" has no logo

  Scenario: An SVG that runs a script is not a logo
    When I give the subject "programming-in-go" of "languages" an SVG logo with a script
    Then I am told the SVG can't be shown safely
    And the subject "programming-in-go" of "languages" has no logo

  Scenario: A logo of more than 1 MB is refused
    When I give the subject "programming-in-go" of "languages" a logo of 2 MB
    Then I am told a logo is up to 1 MB
    And the subject "programming-in-go" of "languages" has no logo

  Scenario: A subject the course doesn't have
    When I give the subject "fortran" of "languages" the logo "gopher.png"
    Then I am told there is no subject "fortran" in "languages"

  Scenario: Readers see the logo, and only the owners change it
    Given I have given the subject "programming-in-go" of "languages" the logo "gopher.png"
    And I have shared the course "languages" with "tom" as a reader
    When the student "tom" gives the subject "programming-in-go" of "languages" the logo "gopher.svg"
    Then the student "tom" is not allowed to do that
    And the student "tom" sees the logo "gopher.png" of the subject "programming-in-go" of "languages"

  Scenario: The logo goes with the subject when it is deleted
    Given I have given the subject "programming-in-go" of "languages" the logo "gopher.png"
    When I delete the subject "programming-in-go" from "languages"
    And I create the subject "Programming in Go" in "languages"
    Then the subject "programming-in-go" of "languages" has no logo
