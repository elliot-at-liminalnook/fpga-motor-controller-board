// SPDX-License-Identifier: GPL-3.0-or-later
// Local executable for KiPI's polygon edges. SI units here are mm.
// CGAL Constrained_Delaunay_triangulation_2 uses exact orientation predicates.
// The calling process classifies all finite triangles against the holed polygon.
#include <CGAL/Constrained_Delaunay_triangulation_2.h>
#include <CGAL/Exact_predicates_inexact_constructions_kernel.h>
#include <CGAL/Triangulation_vertex_base_with_info_2.h>
#include <array>
#include <cstdint>
#include <cstdio>
#include <vector>
#include <stdexcept>

using kernel = CGAL::Exact_predicates_inexact_constructions_kernel;
using vb = CGAL::Triangulation_vertex_base_with_info_2<int32_t,kernel>;
using fb = CGAL::Constrained_triangulation_face_base_2<kernel>;
using tds = CGAL::Triangulation_data_structure_2<vb,fb>;
using cdt = CGAL::Constrained_Delaunay_triangulation_2<kernel,tds,CGAL::Exact_predicates_tag>;
using xy = std::array<double,2>;
using edge = std::array<int32_t,2>;
using face = std::array<int32_t,3>;

template <typename T> void read_items(T* p, size_t n) {
    if (fread(p, sizeof(T), n, stdin)!=n) throw std::runtime_error("truncated mesh input");
}
template <typename T> void write_items(const T* p, size_t n) {
    if (fwrite(p, sizeof(T), n, stdout)!=n) throw std::runtime_error("short mesh write");
}
int main() try {
    edge sizes;
    read_items(&sizes,1);
    const auto [n,m] = sizes;
    if (n<3 || n>3000000 || m<3 || m>6000000) throw std::runtime_error("invalid mesh size");
    std::vector<xy> points(n);
    std::vector<edge> segments(m);
    read_items(points.data(),n);
    read_items(segments.data(),m);
    std::vector<kernel::Point_2> input;
    input.reserve(n);
    for (auto [x,y] : points) input.emplace_back(x,y);
    cdt tree;
    tree.insert(input.begin(), input.end());
    // Process the snapped constraints between exact input points, including
    // any interior vertices on a segment. Keep the original polygon holes.
    for (auto [i,j] : segments) tree.insert_constraint(input.at(i),input.at(j));
    points.clear();
    for (auto v=tree.finite_vertices_begin();v!=tree.finite_vertices_end();++v) {
        v->info() = int32_t(points.size());
        points.push_back({v->point().x(),v->point().y()});
    }
    std::vector<face> triangles;
    triangles.reserve(tree.number_of_faces());
    for (auto t=tree.finite_faces_begin();t!=tree.finite_faces_end();++t) {
        triangles.push_back({t->vertex(0)->info(),t->vertex(1)->info(),t->vertex(2)->info()});
    }
    sizes={int32_t(points.size()), int32_t(triangles.size())};
    write_items(&sizes,1);
    write_items(points.data(), points.size());
    write_items(triangles.data(), triangles.size());
    return 0;
} catch (const std::exception& ex) {
    fprintf(stderr,"%s\n",ex.what());
    return 1;
}
