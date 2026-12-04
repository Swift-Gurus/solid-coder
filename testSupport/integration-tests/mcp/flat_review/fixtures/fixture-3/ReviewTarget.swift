protocol ProfileAccess {
    func load() -> Int
    func save(_ profile: Int)
}

struct Profile: ProfileAccess {
    func load() -> Int {
        1
    }
}

extension Profile {
    func save(_ profile: Int) {
        print(profile)
    }
}
