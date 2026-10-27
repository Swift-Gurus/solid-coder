import Testing

/**
 solid-name: testGreeting_whenReadingItsLength_returnsFive
 solid-category: unit-test
 solid-description: Checks the length of a greeting.
 */
@Test
func testGreeting_whenReadingItsLength_returnsFive() {
    let greeting = "Hello"
    #expect(greeting.count == 5)
}
