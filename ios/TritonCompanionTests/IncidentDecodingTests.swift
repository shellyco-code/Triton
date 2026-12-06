import XCTest
@testable import TritonCompanion

/// Decodes a `GET /incidents` response produced by the real Python serializer
/// (see tests/test_api_contract.py), so API changes can't silently break the app.
final class IncidentDecodingTests: XCTestCase {
    private func loadFixture() throws -> [Incident] {
        let url = try XCTUnwrap(Bundle(for: Self.self).url(forResource: "incidents", withExtension: "json"))
        return try JSONDecoder().decode([Incident].self, from: Data(contentsOf: url))
    }

    func testDecodesServerResponse() throws {
        let incidents = try loadFixture()
        XCTAssertEqual(incidents.count, 2)
        for incident in incidents {
            XCTAssertNotNil(incident.detectedDate, "detected_at should parse as ISO-8601")
        }
    }

    func testRestartProposalCanBeApproved() throws {
        let worker = try XCTUnwrap(try loadFixture().first { $0.podName == "orders-worker-7d9f8-x2kqp" })
        XCTAssertTrue(worker.canApproveRestart)
        XCTAssertEqual(worker.proposedActionType, "restart_pod")
        XCTAssertEqual(worker.toolTrace.count, 3)
        XCTAssertEqual(worker.toolTrace[1].inputDescription, "previous=true")
        XCTAssertEqual(worker.toolTrace[2].ok, false)
        XCTAssertNotNil(worker.toolTrace[2].error)
    }

    func testManualFixCannotBeApproved() throws {
        let api = try XCTUnwrap(try loadFixture().first { $0.podName == "api-5cc59-lzfzl" })
        XCTAssertFalse(api.canApproveRestart)
        XCTAssertEqual(api.actionStatus, "manual_intervention")
        XCTAssertNil(api.executedDate)
    }
}
