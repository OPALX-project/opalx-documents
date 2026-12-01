/** Read-only geometry investigation using the actual parsed PSI sector placements. */
#include "Ippl.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>

#include "Utility/Inform.h"

#include "AbsBeamline/CyclotronSector.h"
#include "AbsBeamline/EndFieldModel/EndFieldModelManager.h"
#include "AbstractObjects/BeamSequence.h"
#include "AbstractObjects/OpalData.h"
#include "Algorithms/DefaultVisitor.h"
#include "Algorithms/ExternalFieldRayTracker.h"
#include "Beamlines/Beamline.h"
#include "Elements/OpalBeamline.h"
#include "Fields/Fieldmap.h"
#include "OpalConfigure/Configure.h"
#include "OpalParser/FileStream.h"
#include "OpalParser/OpalParser.h"
#include "PartBunch/PartBunch.h"
#include "Structure/Beam.h"
#include "Utilities/OpalException.h"
#include "Utilities/ResultJson.h"
extern Inform* gmsg;
namespace {
    class Visitor : public DefaultVisitor {
        OpalBeamline& runtime;
        PartBunch_t& bunch;
        void applyDefault(const ElementBase& e) override {
            if (!e.getName().empty() && e.getName().front() == '#')
                return;
            if (e.getType() != ElementType::CYCLOTRONSECTOR)
                throw OpalException("probe", "Expected sectors only.");
            runtime.visit(e, *this, bunch);
        }

    public:
        Visitor(const Beamline& l, OpalBeamline& r, PartBunch_t& b)
            : DefaultVisitor(l, false, false)
            , runtime(r)
            , bunch(b) {}
    };
    std::array<double, 3> xyz(const Vector_t<double, 3>& v) {
        return {v[0], v[1], v[2]};
    }
    void run(const std::string& input, const std::string& output) {
        Configure::configure();
        OpalData::getInstance()->storeInputFn(input);
        OpalParser().run(new FileStream(input));
        auto* sequence = BeamSequence::find("MYCYCL");
        auto* beam     = Beam::find("BEAM0");
        sequence->prepareForTracking();
        PartBunch_t bunch({beam->getCharge()}, {beam->getMass()}, {beam}, {0}, 1, "LF2", {});
        OpalBeamline lattice(sequence->fetchLine()->getOrigin3D(),
                             sequence->fetchLine()->getInitialDirection());
        Visitor visitor(*sequence->fetchLine(), lattice, bunch);
        visitor.execute();
        lattice.prepareSections();
        std::vector<std::shared_ptr<ElementBase>> sectors;
        for (auto& e : lattice.getElements())
            sectors.push_back(e);
        std::sort(sectors.begin(), sectors.end(), [](auto& a, auto& b) {
            return a->getName() < b->getName();
        });
        std::ofstream csv(output + "/seam-scan.csv");
        csv << std::setprecision(17);
        csv << "seam,radius,offset_m,support_count,body_count,owners\n";
        const double pi = std::acos(-1.0), angle = pi / 4;
        std::size_t zero = 0, multiple = 0, queries = 0;
        for (unsigned seam = 0; seam < 8; ++seam)
            for (double r : {1.91, 2.049, 2.1315016372589941, 3.3, 4.69})
                for (double d : {-1e-12, -1e-14, -1e-15, -5e-16, -1e-16, 0., 1e-16, 5e-16, 1e-15,
                                 1e-14, 1e-12}) {
                    const double phi = seam * angle;
                    const Vector_t<double, 3> p(r * std::cos(phi) - d * std::sin(phi), 0,
                                                r * std::sin(phi) + d * std::cos(phi));
                    const auto selected = lattice.getElements(p);
                    const auto owners   = lattice.getBodyElements(p);
                    csv << seam << ',' << r << ',' << d << ',' << selected.size() << ','
                        << owners.size() << ',';
                    for (const auto& e : selected)
                        csv << e->getName() << ' ';
                    csv << '\n';
                    ++queries;
                    zero += selected.empty();
                    multiple += selected.size() > 1;
                }
        // Counterexample study only: independently snapping local endpoints can
        // move the ambiguity to the edge of the snap band rather than remove it.
        std::ofstream snap(output + "/epsilon-scan.csv");
        snap << std::setprecision(17);
        snap << "seam,radius,offset_m,snapped_owners\n";
        const double epsilon = std::numeric_limits<double>::epsilon(), tolerance = 64 * epsilon;
        for (unsigned seam = 0; seam < 8; ++seam)
            for (double r : {1.91, 2.1315016372589941, 3.3, 4.69})
                for (int increment = -16; increment <= 16; ++increment) {
                    const double d   = -r * tolerance + increment * r * epsilon / 2;
                    const double phi = seam * angle;
                    const Vector_t<double, 3> world(r * std::cos(phi) - d * std::sin(phi), 0,
                                                    r * std::sin(phi) + d * std::cos(phi));
                    unsigned count = 0;
                    for (const auto& e : sectors) {
                        const auto descriptor =
                            dynamic_cast<CyclotronSector*>(e.get())->deviceField();
                        const auto local = lattice.transformToLocalCS(e, world);
                        double theta     = std::atan2(local[2], local[0] + descriptor.radius);
                        if (std::abs(theta) <= tolerance)
                            theta = 0;
                        if (std::abs(theta - descriptor.angle) <= tolerance)
                            theta = descriptor.angle;
                        count += theta >= 0 && theta < descriptor.angle;
                    }
                    snap << seam << ',' << r << ',' << d << ',' << count << '\n';
                }
        opalx::report::ResultJsonWriter j;
        const Vector_t<double, 3> probe(2.1315016372589941, 0, 0);
        j.object(nullptr, [&] {
            j.numbers("probe_position_m", xyz(probe));
            j.number("scan_queries", queries);
            j.number("scan_unowned", zero);
            j.number("scan_multiple", multiple);
            j.array("sectors", [&] {
                for (const auto& e : sectors) {
                    auto* sector          = dynamic_cast<CyclotronSector*>(e.get());
                    const auto descriptor = sector->deviceField();
                    const auto pose       = lattice.getCSTrafoLab2Local(e);
                    const auto local      = pose.transformTo(probe);
                    const double x = local[0] + descriptor.radius, z = local[2];
                    const double theta = std::atan2(z, x);
                    Vector_t<double, 3> electric(0), magnetic(0);
                    sector->apply(local, Vector_t<double, 3>(0), 0, electric, magnetic);
                    j.object(nullptr, [&] {
                        j.text("name", e->getName());
                        j.number("nominal_radius_m", descriptor.radius);
                        j.number("angle_rad", descriptor.angle);
                        j.numbers("origin_m", xyz(pose.getOrigin()));
                        j.numbers("centre_m", xyz(pose.transformFrom({-descriptor.radius, 0, 0})));
                        j.numbers("local_position_m", xyz(local));
                        j.number("local_radial_x_m", x);
                        j.number("local_z_m", z);
                        j.number("theta_rad", theta);
                        j.number("theta_minus_exit_rad", theta - descriptor.angle);
                        j.number("theta_minus_exit_ulps",
                                 (theta - descriptor.angle)
                                     / (std::nextafter(descriptor.angle,
                                                       std::numeric_limits<double>::infinity())
                                        - descriptor.angle));
                        j.number("inside", sector->isInside(local));
                        j.numbers("local_field_T", xyz(magnetic));
                        std::ostringstream hex;
                        hex << std::hexfloat << "radius=" << descriptor.radius << " x=" << x
                            << " z=" << z << " theta=" << theta << " angle=" << descriptor.angle;
                        j.text("hex", hex.str());
                        j.array("rotation", [&] {
                            const auto a = pose.getRotationMatrix();
                            for (unsigned i = 0; i < 3; ++i)
                                j.numbers(nullptr, std::array{a(i, 0), a(i, 1), a(i, 2)});
                        });
                    });
                }
            });
        });
        opalx::report::writeResult("seam probe", output + "/geometry.json", j.str());
    }
}  // namespace
int main(int argc, char** argv) {
    if (argc != 3)
        return 2;
    const std::string input = argv[1], output = argv[2];
    ippl::initialize(argc, argv);
    gmsg     = new Inform("seam probe");
    int code = 0;
    try {
        run(input, output);
    } catch (const OpalException& e) {
        std::cerr << e.where() << ": " << e.what() << '\n';
        code = 1;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        code = 1;
    }
    Fieldmap::clearDictionary();
    endfieldmodel::EndFieldModelManager::clearEFMManager();
    releaseTransferMapStorage();
    delete gmsg;
    gmsg = nullptr;
    ippl::finalize();
    return code;
}
