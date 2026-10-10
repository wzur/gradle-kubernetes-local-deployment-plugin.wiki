This project started as an effort to learn more about Gradle internals.

It is a by-product of a take-home task during a recruitment process. Another motivation was to understand some of the Gradle internals, such as convention plugins and the `buildSrc` or `build-logic` folders I had seen in other Gradle projects.

As a side note, after the first version of the plugin had been created, I watched [Casey Muratori] on [The Pragmatic Engineer]. In that interview, Casey talks about understanding the internals of hardware, how learning to read assembly code can help, and how satisfying that can be. I had exactly that feeling about Gradle.

So, if you want to follow in my footsteps, here it is.

## Gradle documentation

It will come as no surprise that I started with the [Gradle User Manual]. The main reason was that there was much more for me to learn than just how to write a Gradle plugin. In other words, I had never read it properly before taking on this project, so if you haven't done so, just do it at your own pace.

From the Gradle author point of view, the most interesting material is in the [Creating Plugin] section:

- [Pre-compiled Script Plugins] page explains those _magic_ convention plugins I saw in `buildSrc` or in `build-logic` folders in Gradle project at work,
- [Binary Plugin] and all pages after that in the [Creating Plugin] section show how to write one.

The [Intermediate Tutorial] also has a very interesting [Writing Plugins] page, which is a much shorter version of the above, and it ends with a link to the [Creating Plugin] page.

The [Advanced Tutorial] is all about writing a binary plugin.

Another topic I wanted to learn about was how sharing the build logic works, and there are two main entries:

- [Sharing Build Logic] page explains what `buildSrc` is and how it is special for Gradle
- [Composite Builds] page talks about composite builds, and how it can be used to share build logic the same way as `buildSrc` does.

> [!TIP]
> Composite builds since Gradle 9 are the [recommended way](https://docs.gradle.org/current/userguide/best_practices_structuring_builds.html#favor_composite_builds) to structure and share custom build logic across projects. That link was a really good catch, deeply buried in [Best Practices] index.

## References

* [Casey Muratori] - Interview with software performance expert Casey Muratori on why performant code matters and why it is often ignored.
* [The Pragmatic Engineer] - YouTube channel by Gergely Orosz featuring interviews about software engineering, Big Tech, and startups.
* [Gradle User Manual] - Official Gradle documentation for users and build authors.
* [Creating Plugin] - Gradle documentation covering the advanced plugin model and plugin authoring concepts.
* [Pre-compiled Script Plugins] - Gradle documentation about script plugins compiled ahead of time.
* [Binary Plugin] - Gradle documentation covering the advanced binary plugin model.
* [Intermediate Tutorial] - Gradle's introductory tutorial for learning the basics of a Gradle project.
* [Writing Plugins] - Gradle documentation for writing and using Gradle plugins.
* [Advanced Tutorial] - Gradle's tutorial focused on building a binary plugin.
* [Sharing Build Logic] - Gradle documentation explaining what `buildSrc` is and why it is special.
* [Composite Builds] - Gradle documentation on composite builds and sharing build logic across projects.
* [Best Practices] - Gradle recommendations and guidance for structuring builds effectively.

[Casey Muratori]: https://www.youtube.com/watch?v=8xBJPa_480Q "An interview with Casey Muratori"
[The Pragmatic Engineer]: https://www.youtube.com/@pragmaticengineer "The Pragmatic Engineer"
[Gradle User Manual]: https://docs.gradle.org/current/userguide/userguide.html "Gradle User Manual"
[Creating Plugin]: https://docs.gradle.org/current/userguide/plugin_introduction_advanced.html "Creating Plugin"
[Pre-compiled Script Plugins]: https://docs.gradle.org/current/userguide/pre_compiled_script_plugin_advanced.html "Pre-compiled Script Plugins"
[Binary Plugin]: https://docs.gradle.org/current/userguide/binary_plugin_advanced.html "Binary Plugin"
[Intermediate Tutorial]: https://docs.gradle.org/current/userguide/part1_gradle_init_project.html "Intermediate Tutorial"
[Writing Plugins]: https://docs.gradle.org/current/userguide/part7_writing_plugins.html "Writing Plugins"
[Advanced Tutorial]: https://docs.gradle.org/current/userguide/part1_gradle_init_plugin.html "Advanced Tutorial"
[Sharing Build Logic]: https://docs.gradle.org/current/userguide/sharing_build_logic_between_subprojects.html "Sharing Build Logic"
[Composite Builds]: https://docs.gradle.org/current/userguide/composite_builds.html "Composite Builds"
[Best Practices]: https://docs.gradle.org/current/userguide/best_practices_index.html "Best Practices"
