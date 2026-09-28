from .motion.preview import motion_preview


def execute(command, config, args):
    if command=="motion-preview":
        return motion_preview(config,args.at)
    if command=="analyze":
        from .editorial.planner import analyze
        return analyze(config)
    if command=="plan":
        from .editorial.planner import make_plans
        return make_plans(config)
    raise ValueError("Модуль ещё не подключён: " + command)
