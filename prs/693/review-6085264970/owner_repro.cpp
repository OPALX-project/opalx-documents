// Reuse the existing C++ fixture; run only this additional diagnostic case.
#include "/Users/adelmann/git/opalx-match/unit_tests/Algorithms/TestOrbitThreader.cpp"

TEST_F(OrbitThreaderTest, Review6085264970TwoPublishedSharedBeamlines) {
    auto bunch = makeBunch(0);
    DummyBeamline line;
    DefaultVisitor visitor(line, false, false);
    DriftRep drift("SHARED");
    drift.getGeometry().setElementLength(.1);
    drift.setCSTrafoGlobal2Local(CoordinateSystemTrafo());
    drift.fixPosition();
    OpalBeamline a;
    a.visit(drift, visitor, *bunch);
    a.prepareSections();
    OpalBeamline b(a);
    const auto publish = [&](OpalBeamline& lattice, double momentum) {
        PartData particle(1, 9.382720813e8, 1e6);
        auto entrance = LinearTransferMapBuilder::initialFrame(lattice, {0, 0, momentum});
        entrance.momentum = {0, 0, momentum};
        auto exit = entrance;
        exit.position[2] = exit.pathLength = .1;
        exit.time = .1 * std::sqrt(1 + momentum * momentum) / (momentum * Physics::c);
        LinearTransferMapBuilder builder(lattice, particle, 1e-11);
        const auto result = builder.build({{entrance}, {exit}}, 0);
        std::vector<std::pair<std::shared_ptr<ElementBase>, LinearTransferMapAttachment>> attachments;
        std::map<std::shared_ptr<ElementBase>, std::size_t,
                 std::owner_less<std::shared_ptr<ElementBase>>> ordinal;
        for (const auto& segment : result.segments)
            for (const auto& owner : segment.owners)
                attachments.push_back({owner, {segment.map, ordinal[owner]++}});
        EXPECT_FALSE(attachments.empty());
        lattice.publishTransferMapPass(result.pass, attachments);
        return result.pass;
    };
    const auto passA = publish(a, 1);
    const auto passB = publish(b, 2);
    ASSERT_NE(passA->id(), passB->id());
    const auto viewA = a.getLinearTransferMapsInReferenceOrder();
    ASSERT_FALSE(viewA.empty());
    EXPECT_EQ(a.getTransferMapPass(), passA);
    bool fromA = false, fromB = false;
    for (const auto& entry : viewA) {
        fromA |= std::find(passA->segments().begin(), passA->segments().end(), entry.map)
                 != passA->segments().end();
        fromB |= std::find(passB->segments().begin(), passB->segments().end(), entry.map)
                 != passB->segments().end();
    }
    std::cout << "OWNER_MISMATCH A_snapshot=" << a.getTransferMapPass()->id()
              << " B_snapshot=" << passB->id() << " A_view_has_A=" << fromA
              << " A_view_has_B=" << fromB << '\n';
    // The diagnostic succeeds when it reproduces the reported defect.
    EXPECT_FALSE(fromA);
    EXPECT_TRUE(fromB);
    b.clearTransferMaps();
    EXPECT_EQ(a.getTransferMapPass(), passA);
    EXPECT_TRUE(a.getLinearTransferMapsInReferenceOrder().empty());
    std::cout << "CLEAR_MISMATCH A_snapshot_retained=" << bool(a.getTransferMapPass())
              << " A_view_empty=" << a.getLinearTransferMapsInReferenceOrder().empty() << '\n';
}
