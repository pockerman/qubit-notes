Feature: Finishing material, and a subject's progress
  As a student
  I want to mark each material finished once I have studied it
  So that I see how far through each subject I am

  A student marks a material of a course they are a member of as finished, and can take it back.
  It is their own: another student's finishing it changes nothing of theirs. Opening a material's
  sections doesn't finish it (see Reading progress): only the student says they have studied it.

  A subject's progress is how many of its materials the student has finished, of all of them,
  text and video alike, as a percentage rounded down, so 100% is only every material finished.
  Material that failed to process isn't counted, as it can't be studied. A subject with no
  material has nothing to finish, at 0%. A material that is deleted, or moved to another subject,
  takes its being finished with it.

  At the bottom of a material, below its last section or its video, where the student is once
  they have studied it, "Mark as finished" marks it, and "✓ Finished" takes it back. The subject's
  page shows its progress as a bar, e.g. "50% · 1 of 2 materials finished", and marks each of its
  topics, its lessons, whose materials are all finished.

  Background:
    Given I am the student "maria"
    And I have uploaded "fe-basics.md" to "aeronautics/numerical-methods/finite-elements"
    And I have uploaded "fe-assembly.md" to "aeronautics/numerical-methods/finite-elements"
    And I have uploaded "fv-basics.md" to "aeronautics/numerical-methods/finite-volumes"

  Scenario: Nothing is finished to begin with
    Then "fe-basics.md" is not finished
    And my progress in "aeronautics/numerical-methods" is 0 of 3 materials, 0%

  Scenario: Mark a material as finished
    When I mark "fe-basics.md" as finished
    Then "fe-basics.md" is finished
    And my progress in "aeronautics/numerical-methods" is 1 of 3 materials, 33%

  Scenario: Every material finished is 100%
    When I mark "fe-basics.md" as finished
    And I mark "fe-assembly.md" as finished
    And I mark "fv-basics.md" as finished
    Then my progress in "aeronautics/numerical-methods" is 3 of 3 materials, 100%

  Scenario: Marking a material finished again changes nothing
    When I mark "fe-basics.md" as finished
    And I mark "fe-basics.md" as finished
    Then my progress in "aeronautics/numerical-methods" is 1 of 3 materials, 33%

  Scenario: Take it back
    Given I have marked "fe-basics.md" as finished
    When I mark "fe-basics.md" as not finished
    Then "fe-basics.md" is not finished
    And my progress in "aeronautics/numerical-methods" is 0 of 3 materials, 0%

  Scenario: Opening a material's sections doesn't finish it
    When I open every section of "fe-basics.md"
    Then "fe-basics.md" is not finished

  Scenario: Videos count as material
    Given I have uploaded the video "lecture-1.mp4" to "aeronautics/numerical-methods/finite-elements"
    When I mark "lecture-1.mp4" as finished
    Then my progress in "aeronautics/numerical-methods" is 1 of 4 materials, 25%

  Scenario: Each subject has its own progress
    Given I have uploaded "cfd-intro.md" to "aeronautics/fluid-dynamics/introduction"
    When I mark "cfd-intro.md" as finished
    Then my progress in "aeronautics/fluid-dynamics" is 1 of 1 materials, 100%
    And my progress in "aeronautics/numerical-methods" is 0 of 3 materials, 0%

  Scenario: A subject with no material
    Given I have created the subject "Structures" in "aeronautics"
    Then my progress in "aeronautics/structures" is 0 of 0 materials, 0%

  Scenario: My progress is my own
    Given I have shared the course "aeronautics" with "tom" as a reader
    And I have marked "fe-basics.md" as finished
    When the student "tom" marks "fe-assembly.md" as finished
    Then my progress in "aeronautics/numerical-methods" is 1 of 3 materials, 33%
    And the progress of "tom" in "aeronautics/numerical-methods" is 1 of 3 materials, 33%

  Scenario: Someone who isn't a member of the course can't finish its material
    When the student "tom" marks "fe-basics.md" as finished
    Then the student "tom" is not allowed to do that

  Scenario: A deleted material isn't counted
    Given I have marked "fe-basics.md" as finished
    When I delete the material "fe-basics.md" from "aeronautics/numerical-methods/finite-elements"
    Then my progress in "aeronautics/numerical-methods" is 0 of 2 materials, 0%
